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
import glutil
import numpy as np
import aruco
marker_detector = aruco.MarkerDetector()
cam_param = aruco.CameraParameters()
def draw_func():
    global cam_param

    pipeline.do_tick();
    glOrtho(-100,100,-100,100,-1000,1000)

    for c in pipeline.camera_state:
        markers = pipeline.camera_state[c]

        glutil.draw_markers(markers,reference_point)
         
        pipeline.draw_markers(markers,c);
        
pipeline.setup_detector()
glutil.init_window(draw_func)
