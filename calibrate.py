#Sample hello world
import mcam
from cv import*
from cv2 import *
import gen_circlegrid
import os
import numpy as np
itter = 0
def calibrate_camera(cam_points, obj_points,frames, cam_id,f):
    global itter, cameraMatrix1,cameraMatrix2,imagePoints1,imagePoints2,pointCounts,objectPoints,distCoeffs1,distCoeffs2,imageSize
    #perform calibration
    print("calibrating camera")

    criteria = ( TERM_CRITERIA_MAX_ITER+TERM_CRITERIA_EPS, 30,0.0000001)

    h,  w = frames[0].shape[:2]
    print(w,h)
    ret, mtx, dist, rvecs, tvecs = calibrateCamera(obj_points, cam_points, (w,h),flags=CALIB_RATIONAL_MODEL,criteria=criteria)

    print dist
    print mtx
    #optimize matrix
    if itter ==0:
        cameraMatrix1 = mtx
        imagePoints1 = cam_points
        objectPoints = obj_points
        pointCounts = frames
        imageSize = (w,h)

    if itter ==1:
        cameraMatrix2 = mtx
    if cam_num == 0:
        imagePoints1 = cam_points

    if cam_num == 1:
        imagePoints2 = cam_points
        pointCounts += frames

    #newcameramtx, roi=getOptimalNewCameraMatrix(mtx,dist,(w,h),0,(w,h))
    #print(newcameramtx)
    #calculate distortion

    mapx,mapy = initUndistortRectifyMap(mtx,dist,None,mtx,(w,h),CV_32F)


    for img in frames:
        remap(img,mapx,mapy,INTER_LINEAR)
        imshow('undistorted',img);
        waitKey(500)



    #calculate error
    mean_error = 0
    for i in xrange(len(obj_points)):
        imgpoints2, _ = projectPoints(obj_points[i], rvecs[i], tvecs[i], mtx, dist)
        error = norm(cam_points[i],imgpoints2, NORM_L2)/len(imgpoints2)
        mean_error += error

    print "total error: ", mean_error/len(obj_points)

    (dist_map1,dist_map2)= initUndistortRectifyMap(mtx,dist,None,mtx,(w,h),CV_32F)

    f.write("    '"+cam_id+"': {\n")
    f.write('        "dims": ('+str(w)+','+str(h)+'),\n')
    f.write('        "matrix": np.array([')
    for r in mtx:
        f.write('\n            [')
        prepend = ' '
        for n in r:
            f.write(prepend+str(n));
            prepend =', '
        f.write('],')
    f.write('\n        ],dtype=np.float32).reshape(3,3),\n')
    f.write('        "distortion": np.array([');
    for r in dist:
        prepend = ' '
        for n in r:
            f.write(prepend+str(n));
            prepend = ', '
    f.write('],dtype=np.float32),\n')

    f.write('    },\n')
    itter +=1




devs = mcam.initialize()

dev_ids = mcam.get_device_ids(devs)


num_frames = 0;
frame_cnt = 0
ret=0
corners=0
needed_good_frames = 1
cameraMatrix1 = {}
cameraMatrix2 = {}
objectPoints = {}
imagePoints1 = {}
imagePoints2 = {}
pointCounts = {}
distCoeffs1={}
distCoeffs2 ={}
imageSize = {}
R={}
T={}

dev_state =[]
for i in range(0,len(devs)):
    os.system('rm -rf cal-ims-'+dev_ids[i])
    os.system('mkdir cal-ims-'+dev_ids[i])
    state = {
            'num_frames': 0,
            'good_frames': needed_good_frames,
            'id': dev_ids[i],
            'cal-points': [],
            'obj-points': [],
            'frames': []
            }
    dev_state +=[state]

while(1):
    frame_cnt+=1

    show_frame = None
    camera_num = 0
    for dev in devs:
        state = dev_state[camera_num]
        raw_array = mcam.read_frame(dev);
        normalize(raw_array,raw_array,0,255,NORM_MINMAX,CV_8UC1)
	image = GaussianBlur(raw_array,(0,0),3);
        addWeighted(raw_array,1.5,image,-0.5,0,image)
        #raw_array=bilateralFilter(raw_array,4,30,30);
        normalize(raw_array,raw_array,0,255,NORM_MINMAX,CV_8UC1)

        cam_show = cvtColor(raw_array,CV_GRAY2BGR)

        ret,corners = findCirclesGridDefault(raw_array, (gen_circlegrid.circles_wide,gen_circlegrid.circles_tall), flags=CALIB_CB_SYMMETRIC_GRID+CALIB_CB_CLUSTERING)
        if ret==True:
            for c in corners:
                circle(cam_show,(c[0][0],c[0][1]),3,(255,0,255))
            state['good_frames'] -=1
        else:
            state['good_frames'] = needed_good_frames

        putText(cam_show,'Frames until picture: '+str(state['good_frames']),(20,50),FONT_HERSHEY_SIMPLEX,1, (0,0,255),2)
        putText(cam_show,'Frames Taken: '+str(state['num_frames']),(20,80),FONT_HERSHEY_SIMPLEX,1, (0,0,255),2)

        if( state['good_frames'] <=0 ):
            state['good_frames'] = needed_good_frames
            state['cal-points'].append(corners)
            state['obj-points'].append(gen_circlegrid.circle_points)
            state['frames']+=[raw_array]
            imwrite('cal-ims-'+state['id']+'/frame'+str(num_frames)+'.png',raw_array);
            state['num_frames']+=1
        if(state['num_frames']>60):
            putText(cam_show,'Has enough frames',(20,110),FONT_HERSHEY_SIMPLEX,1,(0,255,0),2)


        if(camera_num==0):
            show_frame = cam_show
        else:
            show_frame=np.concatenate((show_frame,cam_show),1)
        camera_num +=1

    imshow('camera',show_frame)
    key = waitKey(5);


    #escape
    if(key==27):
        break
    if(key==32):

        cam_num = 0
        with open('cal_params.py','wb') as f:
            f.write('import numpy as np\n')
            f.write('cameras = {\n')
            for dev in devs:
                state = dev_state[cam_num]

                calibrate_camera(state['cal-points'],state['obj-points'],state['frames'],state['id'],f)

                cam_num += 1
            f.write('}\n')

            f.write("""
import cv2
for k in cameras:
    c = cameras[k]
    (c['dist_map1'],c['dist_map2'])= cv2.initUndistortRectifyMap(c['matrix'],c['distortion'],None,c['matrix'],c['dims'],cv2.CV_32F)
""")
        break;
    stereoCalibrate(objectPoints, imagePoints1, imagePoints2, pointCounts, cameraMatrix1, distCoeffs1, cameraMatrix2, distCoeffs2, imageSize, R, T, E=None, F=None, term_crit=(CV_TERMCRIT_ITER+CV_TERMCRIT_EPS, 30, 1e-6), flags=CV_CALIB_FIX_INTRINSIC)

    with open('stereo_params.py','wb') as s:
        s.write('import numpy as np\n')
        s.write('stereo_calibration\n')
        s.write('stereo_cameraMatrix1\n')
        for r in cameraMatrix1:
            s.write('\n            [')
            prepend = ' '
            for n in r:
                s.write(prepend + str(n));
                prepend = ', '
            s.write('],')
        s.write('\n\n')
        s.write('stereo_distCoeffs1\n')
        for r in distCoeffs1:
            s.write('\n            [')
            prepend = ' '
            for n in r:
                s.write(prepend + str(n));
                prepend = ', '
            s.write('],')
        s.write('stereo_cameraMatrix2\n')
        for r in cameraMatrix2:
            s.write('\n            [')
            prepend = ' '
            for n in r:
                s.write(prepend + str(n));
                prepend = ', '
            s.write('],')
        s.write('\n\n')
        s.write('stereo_distCoeffs2\n')
        for r in distCoeffs2:
            s.write('\n            [')
            prepend = ' '
            for n in r:
                s.write(prepend + str(n));
                prepend = ', '
            s.write('],')
        s.write('\n\n')
        s.write('stereo_Rvec/n')
        for r in R:
            s.write('\n            [')
            prepend = ' '
            for n in r:
                s.write(prepend + str(n));
                prepend = ', '
            s.write('],')
        s.write('stereo_Tvec\n')
        for r in T:
            s.write('\n            [')
            prepend = ' '
            for n in r:
                s.write(prepend + str(n));
                prepend = ', '
            s.write('],')
        s.write('\n\n')
        s.write('stereo_E/n')
        for r in E:
            s.write('\n            [')
            prepend = ' '
            for n in r:
                s.write(prepend + str(n));
                prepend = ', '
            s.write('],')
        s.write('stereo_F/n')
        for r in F:
            s.write('\n            [')
            prepend = ' '
            for n in r:
                s.write(prepend + str(n));
                prepend = ', '
            s.write('],')



    #space

mcam.free(dev)
