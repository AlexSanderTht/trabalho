from intranet.models import TbOs
from a1hub.models import TbServiceOrder

def intranet_to_hub_os():
    os_intra = TbOs.objects.all()

    for os in os_intra:

        pass
    pass