import ezdxf
from ezdxf.addons import Importer
from win32com.client import Dispatch


def a1cad():
    source = ezdxf.readfile(r'C:\Users\alexandre.heliezel\Desktop\top\Bandeja_P.dxf')

    if 'leito' not in source.blocks:
        print("Bloco 'leito' não definido.")
        exit()

    target = ezdxf.readfile(r'C:\Users\alexandre.heliezel\Desktop\top\SX-WC203XXDP.dxf')

    importer = Importer(source, target)
    importer.import_block('leito')

    msp = target.modelspace()

    msp.add_blockref('leito', insert=(70, 190))
    target.saveas('merged.dxf')

    dsapp = Dispatch('DraftSight.Application')
    dsapp.Visible = True
    dsdoc = dsapp.OpenDocument2(r'C:\A1Fer\htdocs\a1ferramentas\weba1\a1hub\merged.dxf', 0, 0)  # Default, Default.
    name = dsdoc.GetSheets()[0].Name  # Model
    dsdoc.GetSheet(name).Activate()


a1cad()
