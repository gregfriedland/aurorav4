#include <math.h>

#define MAX(a,b) ((a) > (b) ? (a) : (b))
#define MIN(a,b) ((a) < (b) ? (a) : (b))

#ifndef PROFILE
#include <Python.h>
#include <numpy/arrayobject.h>


static char module_docstring[] = "This module provides an interface for calculating Bzr values";
static char bzr_docstring[] = "Calculate BZR values.";


void bzr(int width, int height, int numColors, int width2, int height2, int state, int numStates,
         int p, int q, float zoom, float *a, float *b, float *c, int *indices);

static PyObject *bzr_wrap(PyObject *self, PyObject *args);

static PyMethodDef module_methods[] = {
  {"bzr", bzr_wrap, METH_VARARGS, bzr_docstring},
  {NULL, NULL, 0, NULL}
};

PyMODINIT_FUNC init_Bzr(void) {
  PyObject *m = Py_InitModule3("_Bzr", module_methods, module_docstring);
  if (m == NULL)
    return;

  /* Load `numpy` functionality. */
  import_array();
}


static PyObject *bzr_wrap(PyObject *self, PyObject *args) {
  int state, numStates, width, height, width2, height2, p, q, numColors;
  float zoom;
  PyObject *a_obj,*b_obj,*c_obj;
  PyObject *indices_obj;
  
  /* Parse the input tuple */
  if (!PyArg_ParseTuple(args, "iiiiiiiiifOOOO", &width, &height, &numColors, &width2, &height2, &state, &numStates, &p, &q, &zoom, &a_obj, &b_obj, &c_obj,  &indices_obj))
    return NULL;
  
  /* Interpret the input objects as numpy arrays. */
  PyObject *a_arr = PyArray_FROM_OTF(a_obj, NPY_FLOAT, NPY_IN_ARRAY);
  PyObject *b_arr = PyArray_FROM_OTF(b_obj, NPY_FLOAT, NPY_IN_ARRAY);
  PyObject *c_arr = PyArray_FROM_OTF(c_obj, NPY_FLOAT, NPY_IN_ARRAY);
  PyObject *indices_arr = PyArray_FROM_OTF(indices_obj, NPY_INT, NPY_IN_ARRAY);
  
  /* If that didn't work, throw an exception. */
  if (a_arr == NULL || b_arr == NULL || c_arr == NULL || indices_arr == NULL) {
    Py_XDECREF(a_arr);
    Py_XDECREF(b_arr);
    Py_XDECREF(c_arr);
    Py_XDECREF(indices_arr);
    return NULL;
  }
 
  /* Get pointers to the data as C-types. */
  float *a = (float*)PyArray_DATA(a_arr);
  float *b = (float*)PyArray_DATA(b_arr);
  float *c = (float*)PyArray_DATA(c_arr);
  int *indices = (int*)PyArray_DATA(indices_arr);

  bzr(width, height, numColors, width2, height2, state, numStates, p, q, zoom, a, b, c, indices);
  
  /* Clean up. */
  Py_XDECREF(a_arr);
  Py_XDECREF(b_arr);
  Py_XDECREF(c_arr);
  Py_XDECREF(indices_arr);

  /* Build the output tuple */
  PyObject *ret = Py_BuildValue("d", 0);
  return ret;
}
#endif



void bzr(int width, int height, int numColors, int width2, int height2, int state, int numStates,
         int p, int q, float zoom, float *a, float *b, float *c, int *indices) {
  int x, y, i, j;
  int size2 = width2 * height2;
  
  if (state == 0) {
    for (x=0; x<width2; x++) {
      for (y=0; y<height2; y++) {
        float c_a=0, c_b=0, c_c=0;

        for (i=x-1; i<=x+1; i++) {
          //int ii = (i + width2) % width2;
          int ind = (i + width2) % width2 + p * size2;
          for (j=y-1; j<=y+1; j++) {
            ind += (j + height2) % height2;
            //int jj = (j + height2) % height2;
            //int ind = ii + jj * width2 + p * width2 * height2;
            c_a += a[ind];
            c_b += b[ind];
            c_c += c[ind];
          }
        }

        c_a /= 8.9;
        c_b /= 8.9;
        c_c /= 8.9;

        int ind = x + y * width2 + q * size2;
        a[ind] = MIN(MAX(c_a + c_a * ( c_b - c_c ), 0), 1);
        b[ind] = MIN(MAX(c_b + c_b * ( c_c - c_a ), 0), 1);
        c[ind] = MIN(MAX(c_c + c_c * ( c_a - c_b ), 0), 1);
      }
    }
    p = 1-p;
    q = 1-q;
  }
  
  for (x=0; x<width; x++) {
    for (y=0; y<height; y++) {
      int x2 = x * zoom;
      int y2 = y * zoom;
      int ind = x2 + y2*width2;
      float a_p = a[ind + size2*p];
      float a_q = a[ind + size2*q];
      
      // interpolate
      float a_val = a_p*state/numStates + a_q*(numStates-state)/numStates;
//      if (x == 0 && y ==0) {
//        printf("%d: %.2f -> (%.2f) -> %.2f", state, a_q, a_val, a_p);
//      }
      indices[x*height + y] = a_val * (numColors-1);
    }
  }
}

int main(void) {
  int width = 32;
  int height = 17;
  int numColors = 1024;
  int width2 = 64;
  int height2 = 32;
  int state = 0;
  int numStates = 5;
  int p = 0;
  int q = 1;
  float zoom = 0.5;
  float a[width2 * height2 * 2];
  float b[width2 * height2 * 2];
  float c[width2 * height2 * 2];
  int indices[width*height];
  int i;

  for (i=0; i<30*30; i++) {
    bzr(width, height, numColors, width2, height2, state, numStates,
        p, q, zoom, a, b, c, indices);
  }
  return 0;
}


