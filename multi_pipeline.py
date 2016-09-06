import pipeline
import cal_params
import numpy as np
import reference_point
from cv2 import *
import aruco
aruco_detector =aruco.MarkerDetector
pipeline.setup_detector()
state ={}
camera_state ={}
def do_tick(draw_cam_view=False):
    global camera_state
    pipeline.do_tick(draw_cam_view)
    camera_state = pipeline.camera_state
    global state
    for k in state:
    	state[k]['cams_visible'] = 0
        state[k]['visible'] = False
      
    for cam in camera_state:
        #pipeline.draw_markers(camera_state[cam],cam)
        st =camera_state[cam]
        mat = np.matrix(reference_point.reference_points[cam]).reshape(4,4)
        for k in st:
           m = st[k]
           if not m['visible']:
               continue 
           if not k in state or state[k]['cams_visible']==0:
               state[k]=m.copy()
               state[k]['matrix'] =np.array( np.matrix(state[k]['matrix'].reshape(4,4)*mat).reshape(4,4))
               state[k]['cams_visible']= 1
           else:
               st2 = state[k];
             
               st2['cams_visible']+=1
               st2['matrix']+=np.array(np.matrix(m['matrix']).reshape(4,4)*mat.reshape(4,4))
                 
    for k in state:
        st2 = state[k]
        #st2['matrix']/=st2['cams_visible']
        pt = np.array(np.matrix([0,0,0,1])*np.matrix(st2['matrix'])).reshape(4)
        st2['tvec'] = [pt[0]/pt[3],pt[1]/pt[3],pt[2]/pt[3]] 
      
if __name__ == "__main__":
    while(1):
        pipeline.setup_detector()
        do_tick()
        pipeline.draw_markers(state,'combined')
        waitKey(1)
