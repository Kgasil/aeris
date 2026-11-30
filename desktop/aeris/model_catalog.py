"""Curated Ollama tags and advisory recommendations from local hardware."""

from dataclasses import dataclass
import os
from pathlib import Path
import shutil
import sys
from types import MappingProxyType

GIB = 1024 ** 3
ACTIVITIES = MappingProxyType({
    'chat': 'Conversa',
    'vision': 'Tela e imagens',
    'tasks': 'Tarefas',
    'meetings': 'Reuniões',
    'coding': 'Código',
})
APACHE_LICENSE = 'https://www.apache.org/licenses/LICENSE-2.0'


@dataclass(frozen=True)
class ModelSpec:
    tag: str
    name: str
    license_name: str
    license_url: str
    download_bytes: int
    minimum_ram_gib: int
    minimum_disk_gib: int
    activities: tuple[str, ...]
    minimum_ollama: str | None = None

    @property
    def source_url(self):
        return f'https://ollama.com/library/{self.tag}'


# Download sizes are rounded decimal units shown on the exact tag pages.
# RAM and disk floors are Aeris estimates with room for the runtime and OS.
# They cannot guarantee speed, quality, successful download or GPU support.
MODEL_CATALOG = (
    ModelSpec('qwen2.5:1.5b', 'Qwen 2.5 1.5B', 'Apache-2.0', APACHE_LICENSE,
              986_000_000, 6, 3, ('chat', 'tasks', 'meetings')),
    ModelSpec('qwen2.5:0.5b', 'Qwen 2.5 0.5B', 'Apache-2.0', APACHE_LICENSE,
              398_000_000, 3, 2, ('chat', 'tasks')),
    ModelSpec('qwen2.5:7b', 'Qwen 2.5 7B', 'Apache-2.0', APACHE_LICENSE,
              4_700_000_000, 11, 7, ('chat', 'tasks', 'meetings')),
    ModelSpec('phi3:mini', 'Microsoft Phi-3 Mini', 'MIT',
              'https://ollama.com/library/phi3:mini/blobs/fa8235e5b48f',
              2_200_000_000, 7, 5, ('chat', 'tasks', 'meetings')),
    ModelSpec('llama3.2:1b', 'Llama 3.2 1B', 'Llama 3.2 Community License',
              'https://ollama.com/library/llama3.2:1b/blobs/fcc5a6bec9da',
              1_300_000_000, 6, 4, ('chat', 'tasks')),
    ModelSpec('mistral:7b', 'Mistral 7B', 'Apache-2.0', APACHE_LICENSE,
              4_400_000_000, 11, 7, ('chat', 'meetings', 'coding')),
    ModelSpec('deepseek-r1:1.5b', 'DeepSeek-R1 1.5B', 'MIT + base Apache-2.0',
              'https://github.com/deepseek-ai/DeepSeek-R1#7-license',
              1_100_000_000, 6, 4, ('chat',)),
    ModelSpec('qwen2.5-coder:1.5b', 'Qwen 2.5 Coder 1.5B', 'Apache-2.0', APACHE_LICENSE,
              986_000_000, 6, 3, ('coding',)),
    ModelSpec('qwen2.5-coder:0.5b', 'Qwen 2.5 Coder 0.5B', 'Apache-2.0', APACHE_LICENSE,
              398_000_000, 3, 2, ('coding',)),
    ModelSpec('qwen2.5-coder:7b', 'Qwen 2.5 Coder 7B', 'Apache-2.0', APACHE_LICENSE,
              4_700_000_000, 11, 7, ('coding',)),
    ModelSpec('qwen2.5vl:3b', 'Qwen 2.5 VL 3B', 'Apache-2.0', APACHE_LICENSE,
              3_200_000_000, 7, 6, ('vision',), '0.7.0'),
    ModelSpec('gemma3:4b', 'Gemma 3 4B', 'Gemma Terms of Use',
              'https://ollama.com/library/gemma3:4b/blobs/dd084c7d92a3',
              3_400_000_000, 8, 6, ('vision', 'chat'), '0.6.0'),
    ModelSpec('moondream:1.8b', 'Moondream 2', 'Apache-2.0', APACHE_LICENSE,
              1_700_000_000, 6, 5, ('vision',), '0.1.33'),
)
MODEL_BY_TAG = MappingProxyType({model.tag: model for model in MODEL_CATALOG})

# Prefer lightweight text models for interactive tasks. The meeting summary
# can use the larger general model when the device meets the advisory floors.
_PREFERRED = {
    'chat': ('qwen2.5:1.5b', 'qwen2.5:0.5b'),
    'vision': ('qwen2.5vl:3b', 'moondream:1.8b'),
    'tasks': ('qwen2.5:1.5b', 'qwen2.5:0.5b'),
    'meetings': ('qwen2.5:7b', 'qwen2.5:1.5b'),
    'coding': ('qwen2.5-coder:1.5b', 'qwen2.5-coder:0.5b'),
}


def recommend_model(activity, ram_bytes, free_disk_bytes):
    """Suggest a tag for explicit selection when both hardware values are known."""
    if ram_bytes is None or free_disk_bytes is None:
        return None
    for tag in _PREFERRED.get(activity, ()):
        model = MODEL_BY_TAG[tag]
        if ram_bytes >= model.minimum_ram_gib * GIB and free_disk_bytes >= model.minimum_disk_gib * GIB:
            return model
    return None


@dataclass(frozen=True)
class Hardware:
    ram_bytes: int | None
    free_disk_bytes: int | None
    logical_cpus: int | None


def _physical_ram():
    if sys.platform == 'win32':
        import ctypes
        from ctypes import wintypes

        class MemoryStatus(ctypes.Structure):
            _fields_ = [
                ('length', wintypes.DWORD),
                ('memory_load', wintypes.DWORD),
                ('total_physical', ctypes.c_uint64),
                ('available_physical', ctypes.c_uint64),
                ('total_pagefile', ctypes.c_uint64),
                ('available_pagefile', ctypes.c_uint64),
                ('total_virtual', ctypes.c_uint64),
                ('available_virtual', ctypes.c_uint64),
                ('available_extended_virtual', ctypes.c_uint64),
            ]

        status = MemoryStatus()
        status.length = ctypes.sizeof(status)
        read_status = ctypes.WinDLL('kernel32', use_last_error=True).GlobalMemoryStatusEx
        read_status.argtypes = [ctypes.POINTER(MemoryStatus)]
        read_status.restype = wintypes.BOOL
        return status.total_physical if read_status(ctypes.byref(status)) else None
    try:
        pages = os.sysconf('SC_PHYS_PAGES')
        page_size = os.sysconf('SC_PAGE_SIZE')
    except (AttributeError, OSError, ValueError):
        return None
    return pages * page_size if pages > 0 and page_size > 0 else None


def _free_model_disk(model_dir):
    try:
        path = Path(model_dir).absolute()
        for directory in (path, *path.parents):
            if directory.is_dir():
                return shutil.disk_usage(directory).free
    except OSError:
        return None
    return None


def inspect_hardware(model_dir):
    """Read physical RAM and available space on the model-store volume locally."""
    try:
        ram_bytes = _physical_ram()
    except (AttributeError, OSError):
        ram_bytes = None
    return Hardware(ram_bytes, _free_model_disk(model_dir), os.cpu_count())
