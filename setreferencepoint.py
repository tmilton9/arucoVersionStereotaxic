
from OpenGL.GL import *
from OpenGL.arrays import vbo
from OpenGL.GL import shaders

from OpenGL.GLUT import *

from OpenGL.GLU import *
import traceback
from cv2 import *
import aruco
import sys
import pipeline
import features
import numpy as np
from numpy import *
import glutil
# Input: expects Nx3 matrix of points
# Returns R,t
# R = 3x3 rotation matrix
# t = 3x1 column vector
marker_detector = aruco.MarkerDetector()
def rigid_transform_3D(A, B):
    if A.shape[0]==0 or A.shape[1]==0:
        return (np.matrix([[1,0,0],[0,1,0],[0,0,1]]),np.matrix([[0],[0],[0]]))
    assert len(A) == len(B)
    print A.shape, B.shape
    N = A.shape[0]; # total points

    centroid_A = np.mean(A, axis=0)
    centroid_B = np.mean(B, axis=0)
    
    # centre the points
    AA = A - np.tile(centroid_A, (N, 1))
    BB = B - np.tile(centroid_B, (N, 1))

    # dot is matrix multiplication for array
    H = np.transpose(AA) * BB

    U, S, Vt = np.linalg.svd(H)

    R = Vt.T * U.T

    # special reflection case
    if np.linalg.det(R) < 0:
       print "Reflection detected"
       Vt[2,:] *= -1
       R = Vt.T * U.T

    t = (-R*centroid_A.T+centroid_B.T)

    #print t

    return R, t

 
import time
old_time = time.clock()
camera_points = {}
for d in pipeline.dev_ids:
   camera_points[d]=[]
pipeline.setup_detector()

def draw_func():
    global camera_points
    pipeline.do_tick()
    glOrtho(-100,100,-100,100,-1000,1000)
    master_pos = None
    f = None;
    ref_points={}
    
    if 1 :
        f = open('reference_point.py','wb')
        f.write('import numpy as np\n')
        f.write('reference_points={\n')
        reference_points =None
        for camera in camera_points:
            points = camera_points[camera]
       
            print "Calculating reference for "+camera
            if reference_points ==None:
               reference_points = points
            if len(points)==0:
               ref_points[camera]=np.matrix([[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]])
               continue
            #(retval,out,inliers)=estimateAffine3D(np.array(reference_points,dtype=np.float32),np.array(points,dtype=np.float32),confidence=0.99) 
            A = np.matrix(np.array(points,dtype=np.float32))
            B = np.matrix(np.array(reference_points,dtype=np.float32))
            ref_m=np.matrix([[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]])
            
            (R,t)=rigid_transform_3D(A,B)
            ret_R = R
            ret_t = t
            n = A.shape[0]
            R = np.array(R)
            t = np.array(t) 
            #print R,t
            R=R.T

            rot=np.matrix([
	        [R[0][0],R[0][1],R[0][2],0],
	        [R[1][0],R[1][1],R[1][2],0],
	        [R[2][0],R[2][1],R[2][2],0],
	        [0,0,0,1]])
            tran=np.matrix([
	        [1,0,0,0],
	        [0,1,0,0],
	        [0,0,1,0],
	        [t[0][0],t[1][0],t[2][0],1]])
            ref_m = rot*tran
            if camera in ref_points:
                ref_m = ref_m*0.2+ref_points[camera]*0.8
            #ref_m =np.linalg.inv(ref_m) 
	    net_err=0;            
            A2 = (np.tile([1],(len(A),1)))
            A2=np.concatenate((A,A2),1)*ref_m;
            A2 = A2[:,0:3]-B
            A2 = np.linalg.norm(A2,axis=1)
            net_err = np.sum(A2)
            
            #print A2 
            p2 =[]
            r2 =[]
            
            avg_error = net_err/len(A)
            print net_err/len(A)
	    
            f.write('"'+camera+'" : np.array('+str(ref_m.tolist())+'),\n')
            ref_points[camera]=ref_m
        f.write('}\n')
        #return
    common_markers =None
    for camera in pipeline.camera_state:
        
         marks = []
         for m in pipeline.camera_state[camera]:
            if common_markers ==None or m in common_markers:
        	mark = pipeline.camera_state[camera][m]
                if mark['visible']: 
	      	   marks+=[m]
         common_markers= marks
    
    for camera in pipeline.camera_state:
        marker = pipeline.camera_state[camera]
        points =[]
        glutil.draw_markers(marker,ref_points[camera])          
	for k in common_markers:
    
            m = marker[k]
            if m['visible']:
                mat = m['matrix'].reshape(16);
                point_array = [
                   [-features.size*0.5,-features.size*0.5,0,1],
                   [-features.size*0.5,features.size*0.5,0,1],
                   [+features.size*0.5,features.size*0.5,0,1],
                   [+features.size*0.5,-features.size*0.5,0,1],
                ]
                #point_array=[[0,0,0,1]]
                for p in point_array:
                    point = np.array(np.matrix(p).reshape(1,4)*np.matrix(mat.reshape(4,4))).reshape(4)
                    points +=[[point[0]/point[3],point[1]/point[3],point[2]/point[3]]]

	pipeline.draw_markers(marker,camera) 
        camera_points[camera] +=points
   
    #print camera_points 
glutil.init_window(draw_func)

