"""Export one reviewed meeting record as an exclusive local UTF-8 file."""
import os
from pathlib import Path
import stat
import tempfile

from aeris.meeting import minutes
from aeris.verify import _local_path

MAX_EXPORT_BYTES=160*1024


def _destination(raw):
    path=Path(raw)
    if not path.is_absolute() or '..' in path.parts or path.suffix.lower()!='.txt':
        raise ValueError('Escolha um nome novo com extensão .txt em uma pasta local.')
    if os.name=='nt':
        is_reserved=getattr(os.path,'isreserved',None)
        if (is_reserved(path.name) if is_reserved else path.is_reserved()):
            raise ValueError('Escolha um nome de arquivo válido no Windows.')
    path=_local_path(path)
    for folder in (path.parent,) if os.name=='nt' else reversed(path.parents):
        parent=folder.lstat()
        if not stat.S_ISDIR(parent.st_mode) or getattr(parent,'st_file_attributes',0)&0x400:
            raise ValueError('Escolha uma pasta local sem atalhos ou redirecionamentos.')
    try:
        path.lstat()
    except FileNotFoundError:
        return path,(parent.st_dev,parent.st_ino)
    raise FileExistsError('Já existe um item com esse nome. Escolha um novo nome.')


def _publish(temporary,path):
    if os.name=='nt':
        # On Windows, rename fails if the destination already exists.
        os.rename(temporary,path)
    else:
        # POSIX rename can replace a file. A hard link publishes without replacement.
        os.link(temporary,path)


def _write_new(path,parent_identity,data):
    temporary=None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent,prefix='.aeris-ata-',suffix='.tmp',delete=False) as stream:
            temporary=Path(stream.name)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        _,current_parent=_destination(path)
        if current_parent!=parent_identity:
            raise ValueError('A pasta mudou. Escolha novamente o destino.')
        _publish(temporary,path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def export_reviewed_minutes(item, *, is_current, choose_path, confirm):
    """Tie both dialogs and the exported bytes to the same reviewed record."""
    if not is_current():
        raise ValueError('A prévia mudou. Abra e revise a ata novamente.')
    rendered=minutes(item)
    if len(rendered)>MAX_EXPORT_BYTES:
        raise ValueError('Ata acima do limite de exportação.')
    data=rendered.encode('utf-8')
    if len(data)>MAX_EXPORT_BYTES:
        raise ValueError('Ata acima do limite de exportação.')
    raw=choose_path()
    if not raw:
        return None
    if not is_current():
        raise ValueError('A prévia mudou. Abra e revise a ata novamente.')
    path,parent_identity=_destination(raw)
    if not confirm(path):
        return None
    if not is_current():
        raise ValueError('A prévia mudou. Abra e revise a ata novamente.')
    _,current_parent=_destination(path)
    if current_parent!=parent_identity:
        raise ValueError('A pasta mudou. Escolha novamente o destino.')
    _write_new(path,parent_identity,data)
    return path
