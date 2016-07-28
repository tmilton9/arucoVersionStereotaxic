import OpenGL
OpenGL.ERROR_CHECKING=False
from OpenGL.GL import *
from OpenGL.arrays import vbo
from OpenGL.GL import shaders

from OpenGL.GLUT import *

from OpenGL.GLU import *
import traceback

import reference_point
import sys
import pipeline
import multi_pipeline
import glutil
import numpy as np

def draw_func():

    multi_pipeline.do_tick(True);
    glOrtho(-100,100,-100,100,-1000,1000)
    
    markers = multi_pipeline.state
    glutil.draw_markers(markers,None) 
   
    pipeline.draw_markers(markers,"combined");

        

glutil.init_window(draw_func)
