import numpy as np
cimport numpy as np
cimport cython


# convert a matrix of indices into a 1D matrix of pixel values in the format like R11,G11,B11,R12,G12,B12,...
@cython.boundscheck(False) # turn of bounds-checking for entire function
def getLEDValsFromIndices(np.ndarray[int, ndim=2] indices, np.ndarray[np.uint8_t, ndim=1] palR,
                          np.ndarray[np.uint8_t, ndim=1] palG, np.ndarray[np.uint8_t, ndim=1] palB,
                          np.ndarray[np.uint8_t, ndim=1] pixels):

    cdef unsigned int width = indices.shape[0]
    cdef unsigned int height = indices.shape[1]
    cdef unsigned int numColors = palR.shape[0]
    cdef unsigned int x, y
    cdef unsigned int i = 0
    cdef int index

    assert palR.shape[0] == palG.shape[0] == palB.shape[0]
    assert pixels.shape[0] == width*height*3

    for x in range(width):
      for y in range(height):
          index = indices[x,y]
          index = (index+numColors) % numColors
          
          pixels[i] = palR[index]
          i += 1
          pixels[i] = palG[index]
          i += 1
          pixels[i] = palB[index]
          i += 1


# flip values in alternative rows to account for snaking of the strip and clip max values
# layout == 0 when first pixel is right to left
@cython.boundscheck(False) # turn of bounds-checking for entire function
def flipPixelRows(unsigned int width, unsigned int height, np.uint8_t maxVal, np.uint8_t layout,
                  np.ndarray[np.uint8_t, ndim=1] pixels):
    assert pixels.shape[0] == width*height*3

    cdef unsigned int x, y, i
    cdef np.uint8_t tmp
    
    for y in range(height):
        if (layout == 0 and y % 2 == 0) or (layout != 0 and y % 2 == 1):
            # flip
            for x in range(width/2):
                tmp = pixels[x+y*width];
                pixels[x+y*width] = pixels[(width-1-x)+y*width];
                pixels[(width-1-x)+y*width] = tmp;
#                tmp = pixels[x*height+y];
#                pixels[x*height+y] = pixels[(width-1-x)*height+y];
#                pixels[(width-1-x)*height+y] = tmp;

    for i in range(width*height*3):
        if pixels[i] > maxVal: pixels[i] = maxVal

