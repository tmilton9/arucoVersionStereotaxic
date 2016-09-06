import OpenGL
OpenGL.ERROR_CHECKING=False
from OpenGL.GL import *
from OpenGL.arrays import vbo
from OpenGL.GL import shaders

from OpenGL.GLUT import *

from OpenGL.GLU import *
import traceback
import aruco
import reference_point
import sys
import pipeline
import multi_pipeline
import glutil
import numpy as np
ref_markers=None
def key_func(key,x,y):
    global ref_markers
    print (key,x,y)
    if key == ' ':
        global ref_markers
        ref_markers = None
    
delta_markers={}
def draw_func():

    multi_pipeline.do_tick(True);
    glOrtho(-100,100,-100,100,-1000,1000)
    
    markers = multi_pipeline.state
    glutil.draw_markers(markers,None)

    pipeline.draw_markers(markers,"combined")
    global delta_markers
    global ref_markers
    if ref_markers == None:
       ref_markers = {}
       for k in markers:
           ref_markers[k]=markers[k].copy()
       print "set reference"
    for k in markers:
        if k in ref_markers:
             tvec1 = markers[k]['tvec']
             tvec2 = ref_markers[k]['tvec']
             tvec =[]
             tvec_old = [0,0,0]
             diff = 0
             error_old = 0
             if k in delta_markers:
                 error_old = delta_markers[k]['error']
                 tvec_old = delta_markers[k]['tvec']
             for i in range(0,3):
                tvec+=[tvec1[i]-tvec2[i]]
                
             for i in range(0,3):
                tvec[i]=tvec[i]*0.2+tvec_old[i]*0.8
                diff+=tvec[i]*tvec[i]
             delta_markers[k] = markers[k].copy()
             delta_markers[k]['tvec'] = tvec
             delta_markers[k]['error'] =np.sqrt(diff)*0.2+error_old*0.8
           
          
    # pipeline.draw_markers(delta_markers,"delta")
    pipeline.draw_markers(markers,"measured")
    # pipeline.draw_markers(ref_markers,"reference")

marker_detector = aruco.MarkerDetector()
pipeline.setup_detector()
glutil.init_window(draw_func,key_func)
