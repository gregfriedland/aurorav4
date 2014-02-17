#include <Python.h>
#include <math.h>
#include <numpy/arrayobject.h>
#include <stdlib.h>
#include <time.h>

#define MAX(a,b) ((a) > (b) ? (a) : (b))
#define MIN(a,b) ((a) < (b) ? (a) : (b))
#define PI 3.14159

static char module_docstring[] = "This module provides an interface for calculating AlienBlob values";
static char alienblob_docstring[] = "Calculate AlienBlob values.";
static float sineTable[360];

static void init_noise(void);
static float noise(float x, float y, float z, int octaves, float decay);
static void alienblob(int width, int height, int numColors, float zoff, int perlinOctaves,
                      float perlinDecay, float zoom, int *indices);
static PyObject *alienblob_wrap(PyObject *self, PyObject *args);


static PyMethodDef module_methods[] = {
  {"alienblob", alienblob_wrap, METH_VARARGS, alienblob_docstring},
  {NULL, NULL, 0, NULL}
};


PyMODINIT_FUNC init_AlienBlob(void) {
  PyObject *m = Py_InitModule3("_AlienBlob", module_methods, module_docstring);
  if (m == NULL)
    return;
  
  /* Load `numpy` functionality. */
  import_array();
  
  init_noise();
  for (int i = 0; i < 360; i ++) sineTable[i] = sin(i * PI / 180);
}


static PyObject *alienblob_wrap(PyObject *self, PyObject *args) {
  int numColors, width, height;
  int *indices;
  uint8_t *palR, palG, palB, pixels;
  
  PyObject *indices_obj, *palR_obj, *palG_obj, *palB_obj, *pixels_obj;
  
  /* Parse the input tuple */
  if (!PyArg_ParseTuple(args, "iiiOOOOO", &numColors, &width, &height, &indices_obj, &palR_obj, &palG_obj,
                        &palB_obj, &pixels_obj))
    return NULL;
  
  /* Interpret the input objects as numpy arrays. */
  PyObject *indices_arr = PyArray_FROM_OTF(indices_obj, NPY_INT, NPY_IN_ARRAY);
  PyObject *palR_arr = PyArray_FROM_OTF(indices_obj, NPY_UINT8, NPY_IN_ARRAY);
  PyObject *palG_arr = PyArray_FROM_OTF(indices_obj, NPY_UINT8, NPY_IN_ARRAY);
  PyObject *palB_arr = PyArray_FROM_OTF(indices_obj, NPY_UINT8, NPY_IN_ARRAY);
  PyObject *pixels_arr = PyArray_FROM_OTF(indices_obj, NPY_UINT8, NPY_OUT_ARRAY);
  
  /* If that didn't work, throw an exception. */
  if (indices_arr == NULL || palR_arr == NULL || palG_arr == NULL || palB_arr == NULL || pixels_arr == NULL) {
    Py_XDECREF(indices_arr);
    Py_XDECREF(palR_arr);
    Py_XDECREF(palG_arr);
    Py_XDECREF(palB_arr);
    Py_XDECREF(pixels_arr);
    return NULL;
  }
  
  /* Get pointers to the data as C-types. */
  indices = (int*)PyArray_DATA(indices_arr);
  palR = (int*)PyArray_DATA(indices_arr);
  palG = (int*)PyArray_DATA(indices_arr);
  palB = (int*)PyArray_DATA(indices_arr);
  pixels = (int*)PyArray_DATA(indices_arr);
  
  alienblob(width, height, numColors, zoff, perlinOctaves, perlinDecay, zoom, indices);
  
  /* Clean up. */
  Py_XDECREF(indices_arr);
  
  /* Build the output tuple - a dummy value */
  PyObject *ret = Py_BuildValue("f", 0);
  return ret;
}


// convert a matrix of indices into a 1D matrix of pixel values in the format like R11,G11,B11,R12,G12,B12,...
void getLEDValsFromIndices(int numColors, int width, int height,
                           int *indices, uint8_t *palR, uint8_t *palG, uint8_t *palB, uint8_t *pixels) {
  int i=0;
  for (int x=0; x<width; x++) {
    for (int y=0; y<height; y++) {
      int index = indices[y + x*height];
      index = (index+numColors) % numColors;
      
      pixels[i++] = palR[index];;
      pixels[i++] = palG[index];;
      pixels[i++] = palB[index];;
    }
  }
}


// flip values in alternative rows to account for snaking of the strip and clip max values
// layout == 0 when first pixel is right to left
void flipPixelRows(int width, int height, uint8_t maxVal, uint8_t layout, uint8_t *pixels) {
  for (int y=0; y<height; y++) {
    if ((layout == 0 && y % 2 == 0) || (layout != 0 && y % 2 == 1) {
      // flip
      for (int x=0; x<width/2; x++) {
        uint8_t tmp = pixels[x+y*height];
        pixels[x+y*height] = pixels[(width-1-x)+y*height];
        pixels[(width-1-x)+y*height] = tmp;
      }
    } else {
      // don't flip
    }
  }
}









