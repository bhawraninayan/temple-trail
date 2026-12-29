import sys, time, torch
sys.path.insert(0,'/tmp/hy3d')
from PIL import Image
from hy3dgen.rembg import BackgroundRemover
from hy3dgen.shapegen import Hunyuan3DDiTFlowMatchingPipeline
torch.set_num_threads(2)
t=time.time()
img=Image.open('/home/claude/r3d/shrine.png').convert('RGB')
from rembg import remove, new_session
img=Image.open('/home/claude/r3d/shrine_rgba.png'); img.save('/home/claude/r3d/shrine_rgba.png'); print('rembg',round(time.time()-t),flush=True)
p=Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('tencent/Hunyuan3D-2mini',subfolder='hunyuan3d-dit-v2-mini-turbo',use_safetensors=True,device='cpu',dtype=torch.bfloat16)
print('loaded',round(time.time()-t),flush=True)
m=p(image=img,num_inference_steps=8,octree_resolution=192,num_chunks=20000,generator=torch.manual_seed(1234),output_type='trimesh')[0]
m.export('/home/claude/r3d/hy_shape.glb'); print('done',round(time.time()-t),len(m.faces),flush=True)
