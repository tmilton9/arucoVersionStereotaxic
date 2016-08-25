import numpy as np
cameras = {
    '23-140806-005': {
        "dims": (800,600),
        "matrix": np.array([
            [ 1895.61874613, 0.0, 398.412872662],
            [ 0.0, 1782.40671992, 304.760110817],
            [ 0.0, 0.0, 1.0],
        ],dtype=np.float32).reshape(3,3),
        "distortion": np.array([ 0.0135579066644, 2.28576469295, 0.0159906274597, -0.0322883698731, 20.8426877333, -0.0395241648955, -2.85958891307, 66.9077791227],dtype=np.float32),
    },
    '23-141118-006': {
        "dims": (800,600),
        "matrix": np.array([
            [ 2108.37205514, 0.0, 400.611537556],
            [ 0.0, 2108.53473882, 301.327721642],
            [ 0.0, 0.0, 1.0],
        ],dtype=np.float32).reshape(3,3),
        "distortion": np.array([ -0.0919817137567, -16.9302240151, -0.0127814888919, 0.0488789925261, -1301.37036827, 0.154756111953, -40.0387725143, -912.278508105],dtype=np.float32),
    },
}

import cv2
for k in cameras:
    c = cameras[k]
    (c['dist_map1'],c['dist_map2'])= cv2.initUndistortRectifyMap(c['matrix'],c['distortion'],None,c['matrix'],c['dims'],cv2.CV_32F)
