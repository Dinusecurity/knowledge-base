from typing import Optional
from volatility3.framework import interfaces
from volatility3.framework.layers import intel

class VBoxIntelStacker(interfaces.automagic.StackerLayerInterface):
    stack_order = 1
    exclusion_list = []
    @classmethod
    def stack(cls, context, layer_name: str, progress_callback=None) -> Optional[interfaces.layers.DataLayerInterface]:
        base=context.layers[layer_name]
        if isinstance(base,intel.Intel): return None
        new_name=context.layers.free_layer_name('VBoxIntelLayer')
        cp=interfaces.configuration.path_join('IntelHelper',new_name)
        context.config[interfaces.configuration.path_join(cp,'memory_layer')]=layer_name
        context.config[interfaces.configuration.path_join(cp,'page_map_offset')]=0x1ae000
        return intel.WindowsIntel32e(context,config_path=cp,name=new_name,metadata={'os':'Windows'})
