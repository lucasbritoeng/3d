import numpy as np
def wb(x,s=.58,gain=(1.0,1.0,1.02)):
  """balanco de branco: reduz a dominante azul do ceu e amarela das lampadas"""
  L=x@np.array([.2126,.7152,.0722],np.float32); return np.maximum((L[...,None]+(x-L[...,None])*s)*np.array(gain,np.float32),0)
