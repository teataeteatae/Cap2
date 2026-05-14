from .cv_tasks import *
from .mm_tasks import *
from .nlg_tasks import *
from .nlu_tasks import *
from .pretrain_tasks import *
from .ofa_task import OFATask

try:
    from .speech_tasks import *
except ModuleNotFoundError as exc:
    if exc.name != "torchaudio":
        raise
