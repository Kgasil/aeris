"""Read-only Windows Core Audio endpoint names and default roles."""
from contextlib import contextmanager
import ctypes as ct
from dataclasses import dataclass
import os
from uuid import UUID


@dataclass(frozen=True)
class AudioEndpoint:
    name: str
    is_default: bool
    is_communications_default: bool = False


@dataclass(frozen=True)
class AudioEndpoints:
    inputs: tuple[AudioEndpoint, ...]
    outputs: tuple[AudioEndpoint, ...]


class _Guid(ct.Structure):
    _fields_=[('data1',ct.c_uint32),('data2',ct.c_uint16),('data3',ct.c_uint16),('data4',ct.c_ubyte*8)]


class _PropertyKey(ct.Structure):
    _fields_=[('format',_Guid),('id',ct.c_uint32)]


class _PropVariant(ct.Structure):
    # VT_LPWSTR uses the first slot of the native PROPVARIANT value union.
    _fields_=[('type',ct.c_uint16),('reserved',ct.c_uint16*3),
              ('value',ct.c_void_p),('unused',ct.c_void_p)]


def _guid(value):
    return _Guid.from_buffer_copy(UUID(value).bytes_le)


_ENUMERATOR_CLASS=_guid('BCDE0395-E52F-467C-8E3D-C4579291692E')
_ENUMERATOR_INTERFACE=_guid('A95664D2-9614-4F35-A746-DE8DB63617E6')
_FRIENDLY_NAME=_PropertyKey(_guid('A45C254E-DF1C-4EFD-8020-67D146A850E0'),14)
_NOT_FOUND=0x80070490
_CHANGED_MODE=0x80010106
_ACTIVE=1
_CONSOLE=0
_COMMUNICATIONS=2
_RENDER=0
_CAPTURE=1
_LPWSTR=31
_MAX_ENDPOINTS=256
_PTR=ct.c_void_p
_OUT=ct.POINTER(_PTR)
_HRESULT=ct.c_int32


def _code(value):
    return value & 0xFFFFFFFF


def _check(value,operation):
    if value<0:
        raise OSError(f'{operation} falhou (0x{_code(value):08X}).')


def _call(pointer,index,result_type,arg_types,*arguments):
    vtable=ct.cast(pointer,ct.POINTER(ct.POINTER(_PTR))).contents
    method=ct.WINFUNCTYPE(result_type,_PTR,*arg_types)(vtable[index])
    return method(pointer,*arguments)


@contextmanager
def _release(pointer):
    if not pointer.value:
        raise OSError('O serviço de som do Windows retornou um endpoint inválido.')
    try:
        yield pointer
    finally:
        _call(pointer,2,ct.c_uint32,())  # IUnknown::Release


def _endpoint_id(ole,endpoint):
    pointer=_PTR()
    _check(_call(endpoint,5,_HRESULT,(_OUT,),ct.byref(pointer)),'Identificação do dispositivo')
    try:
        if not pointer.value:
            raise OSError('O serviço de som não informou o identificador do dispositivo.')
        return ct.wstring_at(pointer)
    finally:
        ole.CoTaskMemFree(pointer)


def _name(ole,endpoint):
    store=_PTR()
    _check(_call(endpoint,4,_HRESULT,(ct.c_uint32,_OUT),0,ct.byref(store)),
           'Abertura dos dados do dispositivo')  # STGM_READ
    with _release(store):
        value=_PropVariant()
        try:
            _check(_call(store,5,_HRESULT,(ct.POINTER(_PropertyKey),ct.POINTER(_PropVariant)),
                         ct.byref(_FRIENDLY_NAME),ct.byref(value)),'Leitura do nome do dispositivo')
            return ct.wstring_at(value.value) if value.type==_LPWSTR and value.value else ''
        finally:
            ole.PropVariantClear(ct.byref(value))


def _display_entries(rows,default_id,communications_id=None):
    entries=[]
    for endpoint_id,name in rows:
        plain=''.join(char if char.isprintable() else ' ' for char in name).strip()
        plain=plain[:197]+'…' if len(plain)>198 else plain
        entries.append(AudioEndpoint(plain or 'Dispositivo sem nome',
                                     endpoint_id==default_id,endpoint_id==communications_id))
    return tuple(sorted(entries,key=lambda entry:(
        not entry.is_default,not entry.is_communications_default,entry.name.casefold(),
    )))


def _default_endpoint_id(ole,enumerator,direction,role):
    endpoint=_PTR()
    hr=_call(enumerator,4,_HRESULT,(ct.c_int,ct.c_int,_OUT),direction,role,ct.byref(endpoint))
    if _code(hr)==_NOT_FOUND:
        return None
    _check(hr,'Consulta do dispositivo padrão')
    with _release(endpoint):
        return _endpoint_id(ole,endpoint)


def _query_direction(ole,enumerator,direction):
    default_id=_default_endpoint_id(ole,enumerator,direction,_CONSOLE)
    communications_id=_default_endpoint_id(ole,enumerator,direction,_COMMUNICATIONS)
    collection=_PTR()
    _check(_call(enumerator,3,_HRESULT,(ct.c_int,ct.c_uint32,_OUT),
                 direction,_ACTIVE,ct.byref(collection)),'Enumeração dos dispositivos')
    with _release(collection):
        count=ct.c_uint32()
        _check(_call(collection,3,_HRESULT,(ct.POINTER(ct.c_uint32),),ct.byref(count)),
               'Contagem dos dispositivos')
        if count.value>_MAX_ENDPOINTS:
            raise OSError('O Windows informou mais de 256 dispositivos de áudio para esta direção.')
        rows=[]
        for index in range(count.value):
            endpoint=_PTR()
            _check(_call(collection,4,_HRESULT,(ct.c_uint32,_OUT),index,ct.byref(endpoint)),
                   'Acesso ao dispositivo')
            with _release(endpoint):
                rows.append((_endpoint_id(ole,endpoint),_name(ole,endpoint)))
    return _display_entries(rows,default_id,communications_id)


def enumerate_endpoints():
    """Snapshot active endpoints. Never activate an endpoint or open a stream."""
    if os.name!='nt':
        raise OSError('Dispositivos de áudio disponíveis somente no Windows.')
    ole=ct.WinDLL('ole32.dll',winmode=0x800)  # LOAD_LIBRARY_SEARCH_SYSTEM32
    ole.CoInitializeEx.argtypes=[_PTR,ct.c_uint32]
    ole.CoInitializeEx.restype=_HRESULT
    ole.CoUninitialize.argtypes=[]
    ole.CoUninitialize.restype=None
    ole.CoCreateInstance.argtypes=[ct.POINTER(_Guid),_PTR,ct.c_uint32,ct.POINTER(_Guid),_OUT]
    ole.CoCreateInstance.restype=_HRESULT
    ole.CoTaskMemFree.argtypes=[_PTR]
    ole.CoTaskMemFree.restype=None
    ole.PropVariantClear.argtypes=[ct.POINTER(_PropVariant)]
    ole.PropVariantClear.restype=_HRESULT
    hr=ole.CoInitializeEx(None,2)  # COINIT_APARTMENTTHREADED
    if _code(hr)!=_CHANGED_MODE:
        _check(hr,'Inicialização do serviço de som')
    try:
        enumerator=_PTR()
        _check(ole.CoCreateInstance(ct.byref(_ENUMERATOR_CLASS),None,1,
                                   ct.byref(_ENUMERATOR_INTERFACE),ct.byref(enumerator)),
               'Inicialização do diagnóstico de som')  # CLSCTX_INPROC_SERVER
        with _release(enumerator):
            return AudioEndpoints(inputs=_query_direction(ole,enumerator,_CAPTURE),
                                  outputs=_query_direction(ole,enumerator,_RENDER))
    finally:
        if hr>=0:
            ole.CoUninitialize()
