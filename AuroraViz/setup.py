from distutils.core import setup, Extension
import numpy.distutils.misc_util
import os

#os.environ["CFLAGS"] = "-std=c99"
setup(
      ext_modules=[Extension("_AlienBlob", ["_AlienBlob.c"]),
                   Extension("_Bzr", ["_Bzr.c"])],
            include_dirs=numpy.distutils.misc_util.get_numpy_include_dirs(),
      )
