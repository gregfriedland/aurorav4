from distutils.core import setup, Extension
setup(name='libcfftpack',
      ext_modules=[Extension('libcfftpack', ['cfftpack.c'])],
      )
