from ..bornes_config import func_busca_bornes_cadastrados, func_compose_code_for_veias, view_search_info_reguas_bornes, view_update_reguas_bornes_in_db, view_bor_conf_os, view_update_img_bornes_in_db
from ..models import TbFuncaoGeral, TbCadastroReguasOs, TbOsProjeto, TbCadastroReguaBornesDwg
from ..defines import LIST_STRING_UTILIDADE_CABO
from ..utils import create_path_to_dwg
import os
import shutil

