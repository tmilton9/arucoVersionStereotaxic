#
# Visual Servoing
#
# Copyright (c) 2015 Skyler Saleh
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.



import mcam
import cv2
from cv import*
from cv2 import *
from ctypes import *
import time
import features
from PIL import features as im
import numpy as np
import cal_params
import aruco


def round_digits(number,digits):
    p=10.**(digits-1)
    return round(p*number)/p


def setup_detector():
    board_config = aruco.BoardConfiguration('a_board.yml')
    DictFile = str("dictionary.yml")
    aruco.HighlyReliableMarkers.loadDictionary(DictFile)
    cam_param.readFromXMLFile("camera.yml")
    detector = aruco.BoardDetector()
    detector.setParams(board_config,cam_param)
    marker_detector.setThresholdParams(15, 6)
    marker_detector.setCornerRefinementMethod(aruco._aruco.MarkerDetector_SUBPIX)
    marker_detector.enableErosion(True)
    marker_detector.enableLockedCornersMethod(True)
    marker_detector.setWarpSize((128))
    marker_detector.setMinMaxSize(0.0005, 0.5)


devs = mcam.initialize()
dev_ids = mcam.get_device_ids(devs)
last_time = time.clock()


def draw_markers(last_markers,camera_id):
    # print 'in draw_markers'


    waitKey(1);
    num_marks = 0.
    for key in last_markers:
        num_marks=num_marks+1.
    if num_marks ==0:
        return
    marker_rows = 4.
    marker_cols = np.ceil(num_marks/marker_rows)


    mark_sz = 64
    mark_w = 328
    mark_h =64
    marker_norm = np.zeros(mark_w*mark_h*marker_cols*marker_rows*3,dtype=np.uint8).reshape(marker_cols*mark_h,marker_rows*mark_w,3)

    i = 0

    for key in last_markers:
        m = last_markers[key]
        y = i/4
        x = i%4

        if m['visible']:
            marker_norm[y*mark_h:y*mark_h+mark_sz,x*mark_w:x*mark_w+mark_sz]=m['debug'].reshape(mark_sz,mark_sz,3)
            putText(marker_norm, 'Mkr ' + str(m['id']), (x*mark_w+mark_sz+5,y*mark_h+10),FONT_HERSHEY_SIMPLEX,0.5,(255,255,255))
            putText(marker_norm, 'Cam ' + str(m['cam_num']), (x*mark_w+mark_sz+5,y*mark_h+25),FONT_HERSHEY_SIMPLEX,0.5,(255,255,255))
            putText(marker_norm, 'T: '+str(round_digits(m['marker'].Tvec[0],3))+' '+str(round_digits(m['marker'].Tvec[1],3))+' '+str(round_digits(m['marker'].Tvec[2],3))+' ',(x*mark_w+mark_sz+5,y*mark_h+40),FONT_HERSHEY_SIMPLEX,0.5,(255,255,255));
            putText(marker_norm, 'R: '+str(round_digits(m['marker'].Rvec[0]*180./np.pi,3))+' '+str(round_digits(m['marker'].Rvec[1]*180./np.pi,3))+' '+str(round_digits(m['marker'].Rvec[2]*180/np.pi,3))+' ',(x*mark_w+mark_sz+5,y*mark_h+55),FONT_HERSHEY_SIMPLEX,0.5,(255,255,255));
        # putText(marker_norm,'Error: '+str(round_digits(m['error'],5)),(x*mark_w+mark_sz+5,y*mark_h+55),FONT_HERSHEY_SIMPLEX,0.5,(255,255,255));
        # print 'put text loop'
        print str(m['id'])+' visible'
        print 'cam '+str(m['cam_num'])
        i=i+1

    imshow('Stored Markers '+camera_id,marker_norm)
proj_matrix = []
net_state ={}    
camera_state ={}

def do_tick(draw_cam_view=True):
    global marker_detector
    # print 'in do_tick'

    dt = time.clock()-last_time
    print("Took "+str(dt*1000)+" ms ("+str(1./(dt+1e-9))+"fps")
    last_time = time.clock() 
    global last_time, last_marker, proj_matrix
    cam_view=None
    for cam_num in range(0,len(devs)):
        mark_sz = 64
        last_marker = {}
        good_markers = {}
        dev = devs[cam_num]
        dev_id = dev_ids[cam_num]
        img = mcam.read_frame(dev)
        if dev_id in camera_state:
            last_marker = camera_state[dev_id]
        params = cal_params.cameras [dev_id]
        mkr = marker_detector.detect(img, cam_param, .1)


        no_mkr = len(mkr)
        # cam_param.glGetProjMatrix()
        # cam_param.GetProjectionMatrix()
        # proj_matrix = cam_param.glMatrix
        # pose_matrix = cam_param.poseMatrix



        for m in range (0,no_mkr,1):
            mark_new = {}
            ssize = mkr[m].ssize
            mark_new['size'] = ssize
            mark_new['cam_num'] = cam_num
            mark_new['marker'] = mkr[m]
            image = im.Image.open(str(mkr[m].id)+'.png').resize((64,64)).convert('RGB')
            mark_new['debug'] = np.asanyarray(image)
            mark_new['id'] = mkr[m].id
            mark_new['tvec'] = mkr[m].Tvec

            mark_new['rvec'] = mkr[m].Rvec

            mark_new['angle'] = 0
            mark_new['center'] = mkr[m].getCenter()
            mkr[m].draw(img, np.array([255, 255, 255]), 2)
            mkr[m].glGetModelMatrix()
            mkr[m].GetPoseParameters()

            mark_new['gl_matrix'] = mkr[m].glMatrixMkr
            mark_new['cam_matrix'] = proj_matrix
            # mark_new['cam_pose_matrix'] = pose_matrix
            mark_new['pose'] = mkr[m].mkrPos
            mark_new['orentation'] = mkr[m].mkrOrent

            sinz =0
            cosz = 0.5 * features.size


            object_points=np.array([
                [-cosz,-cosz,0.0000],
                [-cosz,+cosz,0],
                [+cosz,+cosz,0.0000],
                [+cosz,-cosz,0],
                ],dtype=np.float64).reshape(4,1,3)

            mark_new['marker'].calculateExtrinsics(0.01,params ['matrix'])
            rvec = mark_new['rvec']
            tvec = mark_new['tvec']
            (pts,jacobian) = projectPoints(object_points,rvec,tvec,params ['matrix'],params ['distortion'])
            # error = norm(pts, corns, NORM_L2) / len(pts)
            #         m ['error'] = error                             # adds error variable to m and populates
            #         if debug :                                      # if debug is True
            #             for p in pts :                              # loop pts with p itter
            #                 circle(reproj, (int(p [0] [0]), int(p [0] [1])), 2, (255, 0, 0), -1)
            #                 if not ret or error > 0.07 :
            #                     continue

            (rot_matrix,jacobian) =Rodrigues(rvec)
            rot1 =np.matrix(np.array([
                    rot_matrix[0][0],rot_matrix[0][1],rot_matrix[0][2],0,
                    rot_matrix[1][0],rot_matrix[1][1],rot_matrix[1][2],0,
                    rot_matrix[2][0],rot_matrix[2][1],rot_matrix[2][2],0,
                    0,0,0,1,
            ],dtype=np.float32).reshape(4,4))
            rot1 =rot1.copy()
            rot2=np.matrix(np.array([
                    rot_matrix[0][0],rot_matrix[0][1],rot_matrix[0][2],0,
                    rot_matrix[1][0],rot_matrix[1][1],rot_matrix[1][2],0,
                    rot_matrix[2][0],rot_matrix[2][1],rot_matrix[2][2],0,
                    0,0,0,1,
            ],dtype=np.float32).reshape(4,4))
            tran = np.matrix([
            [1,0,0,0],
            [0,1,0,0],
            [0,0,1,0],
            [tvec[0],tvec[1],tvec[2],1],])
            m_matrix =tran*rot1*rot2
            m_matrix = np.linalg.inv(np.array(m_matrix,dtype=np.float32).reshape(4,4)).reshape(16)
            mark_new['matrix'] = m_matrix
            (x, y, z) = (0, 1, 0)
            mark_new['visible'] = True
            print 'id', mkr[m].id, 'Cam', cam_num, 'Visible?', mark_new['visible']
            print 'Tvec', mkr[m].Tvec
            print 'Rvec', mkr[m].Rvec
            good_markers[m] = mark_new



        for k in last_marker:
            # print '1st'
            m = last_marker[k]
            m['last_reading'] = m['visible']
            m['visible'] = False

        for j in good_markers:
            # print '2nd'
            m = good_markers[j]
            m['visible'] = True
            m['last_reading'] = False

            if m['id'] in last_marker:
                m2 = last_marker[m['id']]
                # Higher alpha causes a stronger low pass filter
                alpha = 0.5
                if not m2['last_reading']:
                    alpha=0
                m['last_reading']= m2['last_reading']
                m['tvec']=m['tvec']*(1.-alpha)+m2['tvec']*alpha
                m['rvec']=m['rvec']*(1.-alpha)+m2['rvec']*alpha
                m['matrix']=m['matrix']*(1.-alpha)+m2['matrix']*alpha
                for k in m:
                   m2[k]=m[k]
            else:
                last_marker[j] = m



        camera_state[dev_id] = good_markers

        if draw_cam_view:
           if(cam_num==0):
               cam_view=img
           else:
               cam_view=np.concatenate((cam_view,img),1)


    if(draw_cam_view):

        imshow('cameras',cam_view)



marker_detector = aruco.MarkerDetector()
cam_param = aruco.CameraParameters()

if __name__ == "__main__":

    setup_detector()

    while(1):

        do_tick(True);
        for k in camera_state:
            draw_markers(camera_state[k],k)

#mcam.free(dev)
