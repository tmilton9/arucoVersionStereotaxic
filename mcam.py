import usb.core
import usb.util
import numpy as np

import time
from cv2 import *

from cv import *
from struct import *

#These are the USB Endpoints for the Mightex Camera
BulkOutEP1=0x01
BulkInEP1=0x81
BulkInEP2=0x82
BulkInEP6=0x86
#Get Camera Info, including Serial Number (useful for multiple camera setup)
def get_device_info(dev):

    #0x21 =DEVINFO 0x01 =Data Length 0x0=data
    dev.write(BulkOutEP1, pack('BBB',0x21,0x01,0x00) )
    ret = dev.read(BulkInEP1,45)

    revision = ret[2]
    module   = ''.join([chr(x) for x in ret[3:16]])
    serial   = ''.join([chr(x) for x in ret[17:30]])
    date     = ''.join([chr(x) for x in ret[31:44]])

    return (revision,module,serial,date)

#Get cameras firmware version major.minor.revision
def get_firmware_ver(dev):
    #send get firmware command
    dev.write(BulkOutEP1,pack('BBB',0x01,1,0x02))
    ret = dev.read(BulkInEP1,5)
    major = ret[2]
    minor = ret[3]
    revision=ret[4]
    return (major,minor,revision)


#set the camera gain. The range is 0-255
def set_gain(dev, gain):
    dev.write(BulkOutEP1,pack('BBBBB',0x62,3,gain,gain,gain))


#set the pixel resolution of the camera, lower sizes yield higher frame rates
def set_resolution(dev, w, h):
    bin_mode = 0 #dont use binning
    buffer_count=2#double buffer the data
    dev.write(BulkOutEP1,pack('>BBHHBBB',0x60,7,w*(bin_mode+1),h*(bin_mode+1),bin_mode,buffer_count,0))

#This function fetches the frame buffer from the camera, you shouldn't call this directly.
def read_frame_impl(dev, w, h,buff):
    dev.write(BulkOutEP1,pack('BBB',0x34,1,buff),10000)
    #time.sleep(0.0001) 
    usb_buff_size = w*h +(w*h)%512 +512
    ret=dev.read(BulkInEP2,usb_buff_size,10000)
    #print len(ret)
    #ret = ret[0:w*h]
    #print len(ret)
    #print (w,h)
    return np.frombuffer(ret[0:w*h],dtype=np.uint8).reshape(h,w,1)

#Set camera to normal trigger mode and 8 bit grayscale output, also starts the video streaming
def set_work_mode(dev):
    work_mode = 0 #Normal Mode
    bits = 8
    dev.write(BulkOutEP1,pack('BBBB',0x30,2,work_mode,bits))

#Reset the entire camera(similar to a power cycle)
def reset_camera(dev):
    reset_mode = 0x01
    dev.clear_halt(BulkOutEP1)
    dev.clear_halt(BulkInEP1)
    dev.clear_halt(BulkInEP2)
    time.sleep(0.1)
    dev.write(BulkOutEP1,pack('BBB',0x50,1,reset_mode))
    time.sleep(0.75)

#Set the frame exposure time in ms
def set_exposure(dev,exposure_ms):
    dev.write(BulkOutEP1,pack('>BBH',0x63,2,exposure_ms*20))

#Get information about the current buffer state on the camera, you shouldn't call this directly
def get_current_frame_cnt(dev):
    dev.write(BulkOutEP1,pack('BBB',0x33,1,1))
    #time.sleep(0.0001)
    return unpack('>BHHB',dev.read(BulkInEP1,8)[2:8])
    #return (frame,width,height,bin_num)

#drops frames from the cameras buffer, you should not call this function directly
def drop_frames(dev, num_frames):
    dev.write(BulkOutEP1,pack('BBB',0x35,1,num_frames));

import cv2
#Reads a frame from the camera and returns it as a numpy array
def read_frame(dev):
    frames_left=0
    width=0
    height=0

    (frames_left,width,height,bin_num)= get_current_frame_cnt(dev)
    
    #Drop excess frames
    while(frames_left>1 and 0):
        drop_frames(dev,frames_left)
        (frames_left,width,height,bin_num)= get_current_frame_cnt(dev)
    while(frames_left==0 ):
        time.sleep(0.00001) #Sleep while there is no frames left to fetch
        (frames_left,width,height,bin_num)= get_current_frame_cnt(dev)
    return read_frame_impl(dev,width/(bin_num+1),height/(bin_num+1),1)

#Initializes a Mightex Camera Module and starts streaming video.
#Remember to call the free function when you are done with it.
def initialize(resolution=(800,600)):


    #find the mightex camera


    devs = list(usb.core.find(find_all=True,idVendor=0x04b4, idProduct=0x0428))

    if len(list(devs)) == 0:
        raise ValueError('Could not find a Mightex Camera')

    print("Found " +str(len(devs))+" Mightex Cameras")
    for dev in devs:

        # set the active configuration. With no arguments, the first
        # configuration will be the active one
        dev.set_configuration()
        print dev

        #Reset the camera
        dev.reset()
        #time.sleep(0.75)
        reset_camera(dev)

        #Display camera informat
        print get_firmware_ver(dev)
        print get_device_info(dev)

        #Configure default gain, resolution and exposure
        set_gain(dev,32)
        (res_x,res_y) = resolution
        set_resolution(dev,res_x,res_y)
        set_exposure(dev,10)


        #Start the video streaming
        set_work_mode(dev)
    return devs

def get_device_ids(devs):
    ids =[]
    for d in devs:
        (revision,module,serial,date) = get_device_info(d)
        ids+= [serial]
    return ids

#Frees the USB port used by the Mightex Camera.
def free(dev):
    usb.util.dispose_resources(dev)
last_time =0
if __name__ == "__main__":
    from cv2 import *
    import numpy as np
    devs = initialize()

    print(get_device_ids(devs))
    while(1):


        dt = time.time()-last_time
        print("Took "+str(dt*1000)+" ms ("+str(1./(dt+1e-9))+"fps")
        last_time = time.time() 
        cam =0
        cam_view = None
        for dev in devs:
            cam+=1
            raw_array = read_frame(dev);
            if(cam==1):
                cam_view=raw_array
            else:
                cam_view=np.concatenate((cam_view,raw_array),1)



        imshow('cameras',cam_view)
        key = waitKey(5);
        #escape
        if(key==27):
            break

    free(dev)
