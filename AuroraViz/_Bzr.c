
#include <Python.h>
#include <math.h>
#include <numpy/arrayobject.h>

#define MAX(a,b) ((a) > (b) ? (a) : (b))
#define MIN(a,b) ((a) < (b) ? (a) : (b))

static char module_docstring[] = "This module provides an interface for calculating Bzr values";
static char bzr_docstring[] = "Calculate BZR values.";


void bzr(int width, int height, int numColors, int width2, int height2, int state, int numStates,
         int p, int q, double zoom, double *a, double *b, double *c, int *indices);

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
  double zoom;
  PyObject *a_obj,*b_obj,*c_obj;
  PyObject *indices_obj;
  
  /* Parse the input tuple */
  if (!PyArg_ParseTuple(args, "iiiiiiiiidOOOO", &width, &height, &numColors, &width2, &height2, &state, &numStates, &p, &q, &zoom, &a_obj, &b_obj, &c_obj,  &indices_obj))
    return NULL;
  
  /* Interpret the input objects as numpy arrays. */
  PyObject *a_arr = PyArray_FROM_OTF(a_obj, NPY_DOUBLE, NPY_IN_ARRAY);
  PyObject *b_arr = PyArray_FROM_OTF(b_obj, NPY_DOUBLE, NPY_IN_ARRAY);
  PyObject *c_arr = PyArray_FROM_OTF(c_obj, NPY_DOUBLE, NPY_IN_ARRAY);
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
  double *a = (double*)PyArray_DATA(a_arr);
  double *b = (double*)PyArray_DATA(b_arr);
  double *c = (double*)PyArray_DATA(c_arr);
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




void bzr(int width, int height, int numColors, int width2, int height2, int state, int numStates,
         int p, int q, double zoom, double *a, double *b, double *c, int *indices) {
  if (state == 0) {
    for (int x=0; x<width2; x++) {
      for (int y=0; y<height2; y++) {
        double c_a=0, c_b=0, c_c=0;

        for (int i=x-1; i<=x+1; i++) {
          int ii = (i + width2) % width2;
          for (int j=y-1; j<=y+1; j++) {
            int jj = (j + height2) % height2;
            int ind = ii + jj * width2 + p * width2 * height2;
            c_a += a[ind];
            c_b += b[ind];
            c_c += c[ind];
          }
        }

        c_a /= 8.9;
        c_b /= 8.9;
        c_c /= 8.9;

        int ind = x + y * width2 + q * width2 * height2;
        a[ind] = MIN(MAX(c_a + c_a * ( c_b - c_c ), 0), 1);
        b[ind] = MIN(MAX(c_b + c_b * ( c_c - c_a ), 0), 1);
        c[ind] = MIN(MAX(c_c + c_c * ( c_a - c_b ), 0), 1);
      }
    }
    p = 1-p;
    q = 1-q;
  }
  
  for (int x=0; x<width; x++) {
    for (int y=0; y<height; y++) {
      int x2 = x * zoom;
      int y2 = y * zoom;
      double a_p = a[x2 + y2*width2 + width2*height2*p];
      double a_q = a[x2 + y2*width2 + width2*height2*q];
      
      // interpolate
      double a_val = a_p*state/numStates + a_q*(numStates-state)/numStates;
//      if (x == 0 && y ==0) {
//        printf("%d: %.2f -> (%.2f) -> %.2f", state, a_q, a_val, a_p);
//      }
      indices[x*height + y] = a_val * (numColors-1);
    }
  }
}



