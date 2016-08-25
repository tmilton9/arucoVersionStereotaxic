import OpenGL
OpenGL.ERROR_CHECKING=False
from OpenGL.GL import *
from OpenGL.arrays import vbo
from OpenGL.GL import shaders
import OpenGL.raw
from OpenGL.GLUT import *

from OpenGL.GLU import *
import traceback
import aruco

import sys
from cv2 import *
import features
import numpy as np
import time

old_time = time.clock()
marker_detector = aruco.MarkerDetector()

def visible(vis):
    if vis == GLUT_VISIBLE:
        glutIdleFunc(idle)
    else:
        glutIdleFunc(None)


def idle():
    glutPostRedisplay();

def draw_markers(markers):




    # glMatrixMode(GL_MODELVIEW)
    # glLoadIdentity()
    # glMatrixMode(GL_PROJECTION)
    # glLoadIdentity()
    # glOrtho(0, 512, 0, 512, -1.0, 1.0)
    # glViewport(0, 0, 512, 512)
    # glDisable(GL_TEXTURE_2D)
    # glPixelZoom(1, -1)
    # glRasterPos3f(0, 512 - 0.5, -1.0)
    # glDrawPixels(512, 512, GL_RGB, GL_UNSIGNED_BYTE,m['debug'])
    # glMatrixMode(GL_PROJECTION)
    # glLoadIdentity()
    # glLoadMatrixd(proj_matrix)
    #
    #
    # for k in markers:
    #
    #     m = markers[k]
    #     if m['visible']:
    #         glMatrixMode(GL_MODELVIEW)
    #         glLoadIdentity()
    #         glLoadMatrixd(m['gl_matrix'])
    #
    #         glColor3f (1,0,0 )
    #         glBegin(GL_LINES)
    #         glVertex3f(0.0, 0.0, 0.0)
    #         glVertex3f(-1,0.0, 0.0)
    #         glEnd( )
    #
    #         glColor3f ( 0,1,0 )
    #         glBegin(GL_LINES)
    #         glVertex3f(0.0, 0.0, 0.0)
    #         glVertex3f( 0.0,-1, 0.0)
    #         glEnd( )
    #
    #         glColor3f (0,0,1 )
    #         glBegin(GL_LINES)
    #         glVertex3f(0.0, 0.0, 0.0)
    #         glVertex3f(0.0, 0.0, -1)
    #         glEnd( )
    #
    #         glColor3f(1, 0.4, 0.4)
    #         glTranslatef(0, 0, -1 / 2)
    #         glPushMatrix()
    #         glutWireCube(-1)
    #
    #         glPopMatrix()
    glPushMatrix();

    glMultMatrixf(marker_detector.gl_pose)
    for k in markers:

        m = markers[k]
        if m['visible']:
            glPushMatrix();
            if not 'texture' in m:
                m['texture'] = glGenTextures(1);
                m['frames_tex_update'] = 0
            if m['frames_tex_update'] <= 0:
                glBindTexture(GL_TEXTURE_2D,m['texture'])
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)
                glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
                m['frames_tex_update']=3
    	    	glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, m['debug'].shape[0], m['debug'].shape[1], 0, GL_RGB, GL_UNSIGNED_BYTE, m['debug'])
            mat = []
            m['frames_tex_update']-=1

            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D,m['texture'])

            glMultMatrixf(m['matrix'].reshape(16))
            vs = 0.5*features.size

            glBegin(GL_QUADS)
            glTexCoord2f(0,0)
            glVertex3f(-vs,-vs,0)

            glTexCoord2f(1,0)
            glVertex3f(vs,-vs,0)

            glTexCoord2f(1,1)
            glVertex3f(vs,vs, 0)

            glTexCoord2f(0,1)
            glVertex3f(-vs,vs,0)

            glEnd()
            glDisable(GL_TEXTURE_2D)
            glPopMatrix()
    glPopMatrix()
window =None
draw_func =None
old_time = time.clock()
def draw():
    glLoadIdentity();

     
    glDisable(GL_DEPTH_TEST);
    glDisable(GL_CULL_FACE)


    glClearColor(1, 1, 1,1)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT) # Clear The Screen And The Depth Buffer
    glColor3f(1,1,1)

    global old_time
    try:
        draw_func()
    except Exception as exc:
        print "Unexpected error:", sys.exc_info()[0]
        print exc
        traceback.print_exc()
        exit(-1)
    fps = 1./(time.clock()-old_time)
    print(fps)
    old_time = time.clock()
   

    glutSwapBuffers()


def init_window(draw_fun,key_fun=None):
    global draw_func
    draw_func =draw_fun         
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE | GLUT_DEPTH)
    # get a 640 x 480 window
    glutInitWindowSize(512, 512)
    # the window starts at the upper left corner of the screen
    glutInitWindowPosition(0, 0)
    global window
    window = glutCreateWindow("marker_pos")
    import time
    old_time = time.clock()
    if key_fun:
        glutKeyboardFunc(key_fun)
    glutDisplayFunc(draw)
    glutVisibilityFunc(visible)
    glutSetOption(GLUT_ACTION_ON_WINDOW_CLOSE, GLUT_ACTION_GLUTMAINLOOP_RETURNS)
    glutMainLoop()

 
