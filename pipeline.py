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

import time
import features
from PIL import features as im
import numpy as np
import cal_params
import aruco

#Identify the marker id and the rotation of the marker from the bitfield

# def id_marker(marker):
    # bitfield = marker["bitfield"]
    # marker['db-match'] = False
    # if bitfield in features.dictionary :
    #     dict_entry = features.dictionary[bitfield]
    #     marker['db-match'] = True
    #     marker['id'] = dict_entry[0]
    #     marker['angle'] = dict_entry[2]
    #     marker['corners'] = dict_entry[1]



# def sample_marker(marker, theta,radius, marker_size):
#
#     x = marker_size*(np.cos(-theta)*radius+0.5)
#     y = marker_size*(np.sin(-theta)*radius+0.5)
#
#
#     value = marker['normalized'][y,x]>127
#     color = (255,0,0)
#     if value:
#         color = (0,0,255)
#     marker['debug'][y,x]=color;
#     #circle(marker['debug'],(int(x),int(y)),2,color,-1)
#     if value:
#         return 1
#     return 0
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


# def process_image(image,camera_matrix, distortion_coeff,dist_map1,dist_map2,cam_id,debug=False):
#
#     global marker_detector
#     mkr = marker_detector.detect(image, cam_param)
#
#
#
#
#     no_mkr_detected = len(mkr)
#     if no_mkr_detected >= 0:
#         #undistorted = undistort(image,np.array(camera_matrix,dtype=np.float32).reshape(3,3),
#         #        np.array(distortion_coeff,dtype=np.float32))
#         dist_coef=None
#         undistorted = remap(image,dist_map1,dist_map2,CV_INTER_LINEAR)
#         # undistorted = image
#         # dist_coef=np.array(distortion_coeff,dtype=np.float64)
#         #Normalize camera image, to account for different lighting conditions
#
#         #norm_im=bilateralFilter(norm_im,2,50,30)
#         norm_im=normalize(undistorted,None,0,255,NORM_MINMAX,CV_8UC1)
#         #Convert the image into a binary image for tracking
#         (ret,thresh_im) = threshold(norm_im,0,255,THRESH_BINARY+THRESH_OTSU);
#
#         # (ret,thresh_im) = threshold(norm_im,100,255,THRESH_BINARY);
#
#         # thresh_im=Canny(norm_im,lowthresh,lowthresh*ratio,kernel_size)
#         # dilate to remove speckles
#
#         kernel = np.array([
#             [0,1,0],
#             [1,1,1],
#             [0,1,0],
#             ],dtype=np.uint8)
#         erosion_im=thresh_im
#
#         erosion_im = erode(erosion_im,kernel,iterations = 1)
#         erosion_im= dilate(erosion_im,kernel,iterations=1)
#         # Look for all contours visible in the binary image, to try to find the square edges of a marker
#
#         (contours,hier)=findContours(erosion_im.copy(), CV_RETR_LIST,CV_CHAIN_APPROX_TC89_L1)
#
#         too_small =[]
#         not_square=[]
#         cand_conts=[]
#         cand_conts_a = []
#         new_im = []
#         #Simplify contours and eliminate all that are clearly not squares
#         for cont in contours:
#             #Simplify edges into a polygon that is no more than 1% different than the arclength of the contour
#             cont = convexHull(cont,clockwise=True)
#             approx=approxPolyDP(cont,arcLength(cont, True) * 0.03 ,True);
#             # If after simplification the contour does not have four corners, it can't be a square
#
#             if len(approx)!=4:
#                 not_square += [approx]
#                 continue;
#             #Check that the candidate marker is large enough to yield reliable data
#             if abs(contourArea(approx)) < 32:
#                 too_small +=[approx]
#                 continue;
#             cand_conts += [approx]
#             new_im = approx
#
#         for i in range (0,no_mkr_detected,1):
#
#             cand_conts_a += [new_im]
#
#         # Draw the candidates at this point for debug purposes
#         if debug:
#             contour_im = cvtColor(thresh_im,CV_GRAY2BGR)
#             if len(too_small):
#                 drawContours(contour_im,too_small,-1,(255,0,0),thickness=2)
#             if len(not_square):
#                 drawContours(contour_im,not_square,-1,(0,0,255),thickness=2)
#             if len (cand_conts):
#                 drawContours(contour_im,cand_conts,-1,(0,255,0),thickness=2)
#
#         #Refine the corner location of the candidate contours before normalization
#         cand_refined = []
#         win_size  = (6,6)
#         zero_zone = (-1,-1)
#         term_crit = ( CV_TERMCRIT_EPS + CV_TERMCRIT_ITER, 20, 0.000000)
#
#         for cont in cand_conts:
#
#             cont_refined = (cont.copy().astype(np.float32)).reshape(4,2)
#             cornerSubPix(norm_im,cont_refined,win_size,zero_zone,term_crit)
#             cont=[]
#             for cv in cont_refined:
#                 cont += [(cv[0],cv[1])]
#             cand_refined+=[cont]
#
#         # for i in range(0, no_mkr_detected, 1):
#         #     cand_refined += [norm_im]
#
#         if debug:
#             refined_im = cvtColor(norm_im,CV_GRAY2BGR)
#             if len(cand_conts):
#                 drawContours(refined_im,cand_conts,-1,(255,0,0),thickness=2)
#             for c in cand_refined:
#                 line(refined_im,c[0],c[1],(0,255,0),thickness=2)
#                 line(refined_im,c[1],c[2],(0,255,0),thickness=2)
#                 line(refined_im,c[2],c[3],(0,255,0),thickness=2)
#                 line(refined_im,c[3],c[0],(0,255,0),thickness=2)
#
#
#         # Normalize each marker by warping into its own image
#         mark_sz = 64
#         markers =[]
#         #
#         square_to = np.array([(0,0),(mark_sz,0),(mark_sz,mark_sz),(0,mark_sz)],dtype=np.float32).reshape(4,2)
#
#         for cont in cand_refined:
#
#
#             square_from = np.array(cont,dtype=np.float32).reshape(4,2)
#             affine_norm =getPerspectiveTransform(square_from,square_to);
#             norm_image=warpPerspective(norm_im,affine_norm,(mark_sz ,mark_sz) );
#             norm_image = normalize(norm_image,norm_image,0,255,NORM_MINMAX)
#             #(ret,norm_image)=threshold(norm_image,0,255,THRESH_BINARY+THRESH_OTSU)
#             debug_im = cvtColor(norm_image,CV_GRAY2BGR)
#
#             marker = {
#                     'normalized' :   norm_image,
#                     'debug' : debug_im,
#                     'affine_norm' :       affine_norm,
#                     'visible': True,
#                     'contour': cont,
#                     'corners': square_from
#                     }
#
#             markers += [marker]
#
#         #classify each marker
#         aruco_markers = []
#         marker_a = {
#             'zero-failing': True,
#         }
#         for i in range (0,no_mkr_detected,1):
#             aruco_markers += [marker_a]
#
#         good_markers = []
#         i = 0
#         for m in aruco_markers:
#
#             # m = marker
#             # m['zero-failing'] = True
#
#             m['id'] = mkr[i].id
#             m['marker'] = mkr[i]
#             id_marker(m)
#
#             if m['zero-failing'] == False and m['db-match'] == True:
#                 (x, y, z) = (0, 1, 0)
#                 cv2.line(m['debug'], (int(mark_sz * 0.5), int(mark_sz * 0.5)),
#                          (int(mark_sz * 0.5 + x * mark_sz * 0.4), int(mark_sz * 0.5 + y * mark_sz * 0.4)), (0, 255, 0),
#                          2)
#                 cv2.putText(m['debug'], str(m['id']), (int(3), int(15)), FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255))
#
#             good_markers = good_markers + [m]
#             i = 1+i
#
#
#         reproj = norm_im
#         if debug:
#             reproj = cvtColor(norm_im,CV_GRAY2BGR)
#
#         ret_markers=[]
#
#         cosz =0.5*features.size;
#         sinz =0;
#
#         object_points=np.array([
#             [-cosz,-cosz,0.0000],
#             [-cosz,+cosz,0],
#             [+cosz,+cosz,0.0000],
#             [+cosz,-cosz,0],
#             ],dtype=np.float64).reshape(4,1,3)
#
#
#         for m in good_markers:
#             #Calculate Marker Transformation
#
#             corns= m.corners
#             rvec = m['marker'].Rvec
#             tvec = m['marker'].Tvec
#             for i in range(0,25):
#                 (ret, rvec,tvec)=solvePnP(object_points,corns,
#                         camera_matrix,dist_coef,
#                         rvec,tvec, i >0, flags= CV_ITERATIVE)
#
#
#             (pts,jacobian) = projectPoints(object_points,rvec,tvec,camera_matrix,dist_coef)
#
#             error = norm(pts,corns, NORM_L2)/len(pts)
#             m['error']= error;
#             if debug:
#                 for p in pts:
#                    circle(reproj,(int(p[0][0]),int(p[0][1])),2,(255,0,0),-1)
#             if( not ret or error >0.07):
#                 continue;
#
#             m['rvec'] = rvec
#             m['tvec'] = tvec
#
#             (rot_matrix,jacobian) =Rodrigues(rvec)
#
#             rot1 =np.matrix(np.array([
#                     rot_matrix[0][0],rot_matrix[0][1],rot_matrix[0][2],0,
#                     rot_matrix[1][0],rot_matrix[1][1],rot_matrix[1][2],0,
#                     rot_matrix[2][0],rot_matrix[2][1],rot_matrix[2][2],0,
#                     0,0,0,1,
#             ],dtype=np.float32).reshape(4,4))
#
#             rot1 =rot1.copy()
#
#             rvec = np.array([0,0,-m['angle']/180.*np.pi])
#             (rot_matrix,jacobian) =Rodrigues(rvec)
#
#             rot2=np.matrix(np.array([
#                     rot_matrix[0][0],rot_matrix[0][1],rot_matrix[0][2],0,
#                     rot_matrix[1][0],rot_matrix[1][1],rot_matrix[1][2],0,
#                     rot_matrix[2][0],rot_matrix[2][1],rot_matrix[2][2],0,
#                     0,0,0,1,
#             ],dtype=np.float32).reshape(4,4))
#
#
#             tran = np.matrix([
#             [1,0,0,0],
#             [0,1,0,0],
#             [0,0,1,0],
#             [tvec[0],tvec[1],tvec[2],1],
#         ])
#             m_matrix =tran*rot1*rot2
#             m_matrix = np.linalg.inv(np.array(m_matrix,dtype=np.float32).reshape(4,4)).reshape(16)
#
#             m['rvec'] = m['marker'].Rvec
#             m['tvec'] = m['marker'].Tvec
#             m['matrix'] = m_matrix
#             ret_markers+=[m]
#
#         if debug:
#
#             marker_rows = 8.
#             marker_cols = np.ceil(len(markers)/marker_rows)
#
#             marker_norm = np.zeros(mark_sz*mark_sz*marker_cols*marker_rows*3,dtype=np.uint8).reshape(marker_cols*mark_sz,marker_rows*mark_sz,3)
#
#             i = 0
#             for m in markers:
#                 x = i/8
#                 y = i%8
#                 marker_norm[x*mark_sz:x*mark_sz+mark_sz,y*mark_sz:y*mark_sz+mark_sz]=m['debug'].reshape(mark_sz,mark_sz,3)
#                 i=i+1
#
#             imshow('reproj'+cam_id,reproj)
#             imshow('Original'+cam_id,image)
#             imshow('Normalized'+cam_id,norm_im)
#             imshow('Thresh'+cam_id,thresh_im)
#             imshow('Err/Dil'+cam_id,erosion_im)
#             imshow('Contours'+cam_id,contour_im)
#             imshow('Refined'+cam_id,refined_im)
#             if len(markers):
#                 imshow('MarkNorm'+cam_id,marker_norm)
#         return ret_markers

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
    marker_cols = 4.


    mark_sz = 64
    mark_w = 328
    mark_h =64
    marker_norm = np.zeros(mark_w*mark_h*marker_cols*marker_rows*3,dtype=np.uint8).reshape(marker_cols*mark_h,marker_rows*mark_w,3)

    i = 0

    for key in last_markers:
        m = last_markers[key]
        y = i/4
        x = i%4

        marker_norm[y*mark_h:y*mark_h+mark_sz,x*mark_w:x*mark_w+mark_sz]=m['debug']#.reshape(mark_sz,mark_sz,3)
        if m['visible']:
            putText(marker_norm,'Visible',(x*mark_w+mark_sz+5,y*mark_h+10),FONT_HERSHEY_SIMPLEX,0.5,(255,255,255));
            putText(marker_norm,'T: '+str(round_digits(m['marker'].Tvec[0],3))+' '+str(round_digits(m['marker'].Tvec[1],3))+' '+str(round_digits(m['marker'].Tvec[2],3))+' ',(x*mark_w+mark_sz+5,y*mark_h+25),FONT_HERSHEY_SIMPLEX,0.5,(255,255,255));
            putText(marker_norm,'R: '+str(round_digits(m['marker'].Rvec[0]*180./np.pi,3))+' '+str(round_digits(m['marker'].Rvec[1]*180./np.pi,3))+' '+str(round_digits(m['marker'].Rvec[2]*180/np.pi,3))+' ',(x*mark_w+mark_sz+5,y*mark_h+40),FONT_HERSHEY_SIMPLEX,0.5,(255,255,255));
            # putText(marker_norm,'Error: '+str(round_digits(m['error'],5)),(x*mark_w+mark_sz+5,y*mark_h+55),FONT_HERSHEY_SIMPLEX,0.5,(255,255,255));
            print str(m['id'])+'visible'
        i=i+1

    imshow('Stored Markers '+camera_id,marker_norm)

net_state ={}    
camera_state ={}
def do_tick(draw_cam_view=True):
    global marker_detector
    # print 'in do_tick'

    dt = time.clock()-last_time
    print("Took "+str(dt*1000)+" ms ("+str(1./(dt+1e-9))+"fps")
    last_time = time.clock() 
    global last_time, last_marker
    cam_view=None
    for cam_num in range(0,len(devs)):
        mark_sz = 64
        last_marker = {}
        good_markers = []
        dev = devs[cam_num]
        dev_id = dev_ids[cam_num]
        img = mcam.read_frame(dev)
        if dev_id in camera_state:
            last_marker = camera_state[dev_id]
        params = cal_params.cameras [dev_id]
        # good_markers = process_image(img, params ['matrix'],params ['distortion'],params ['dist_map1'],params ['dist_map2'],dev_id,False)
        mkr = marker_detector.detect(img,cam_param)
        mark_new = {}
        tm = 0
        no_mkr = len(mkr)
        ret_mkr = []
        for m in range (0,no_mkr,1):
            ssize = mkr[m].ssize
            mark_new['size'] = ssize
            mark_new['marker'] = mkr[m]
            image = im.Image.open(str(m)+'.png').resize((64,64)).convert('RGB')
            mark_new['debug'] = image
            mark_new['id'] = mkr[m].id
            mark_new['tvec'] = mkr[m].Tvec
            mark_new['rvec'] = mkr[m].Rvec
            mark_new['angle'] = 0

            mkr[m].draw(img, np.array([0, 255, 0]), 2)
            cosz = 0.5 * features.size;
            sinz =0;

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

            good_markers += [mark_new.copy()]

        for k in last_marker:
            m = last_marker[k]
            m['last_reading'] = m['visible']
            m['visible'] = False

        for m in good_markers:
            m['visible'] = True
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
                m['last_reading'] = False
                last_marker[m['id']] = m



        camera_state[dev_id]=last_marker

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
    #
    # board_config = aruco.BoardConfiguration('a_board.yml')
    # DictFile = str("dictionary.yml")
    # aruco.HighlyReliableMarkers.loadDictionary(DictFile)
    # cam_param = aruco.CameraParameters()
    # cam_param.readFromXMLFile("camera.yml")
    # detector = aruco.BoardDetector()
    # detector.setParams(board_config,cam_param)
    # marker_detector.setThresholdParams(15, 6)
    # marker_detector.setCornerRefinementMethod(aruco._aruco.MarkerDetector_SUBPIX)
    # marker_detector.enableErosion(True)
    # marker_detector.enableLockedCornersMethod(True)
    # marker_detector.setWarpSize((128))
    # marker_detector.setMinMaxSize(0.0005, 0.5)
    # marker_vecor = aruco.MarkerVec
    # marker_canadates = aruco.MarkerCode
    setup_detector()
    #
    while(1):
    #
    #     print 'loading cam'
    #
    #     dt = time.clock() - last_time
    #     print("Took " + str(dt * 1000) + " ms (" + str(1. / (dt + 1e-9)) + "fps")
    #     last_time = time.clock()
    #     global last_time, last_marker
    #     cam_view = None
    #     for cam_num in range(0, len(devs)):
    #         last_marker = {}
    #         dev = devs[cam_num]
    #         dev_id = dev_ids[cam_num]
    #         img = mcam.read_frame(dev)
    #         if dev_id in camera_state:
    #             last_marker = camera_state[dev_id]
    #     # load video
    #
    #         markers = marker_detector.detect(img, cam_param)
    #         likelihood = detector.detect_mat(img)
    #         if likelihood > 0.1:
    #             # get board and draw it
    #             board = detector.getDetectedBoard()
    #             board.draw(img, np.array([255, 255, 255]), 2)
    #
    #             print "detected ids: ", ", ".join(str(m.id) for m in board)
    #
    #
    #         # show frame
    #         cv2.imshow("frame", img)
    #         cv2.waitKey(1)

        do_tick(True);
        for k in camera_state:
            draw_markers(camera_state[k],k)

#mcam.free(dev)
