from pathlib import Path
import sys
p=Path(sys.argv[1])/'Modules/ThirdParty/GDCM/src/gdcm/Utilities/gdcmext/mec_mr3_io.c'
s=p.read_text()
if 'HMZ_MINGW' not in s:
 s='// HMZ_MINGW: use matching aligned allocator and deallocator on UCRT.\n#include <malloc.h>\n'+s.replace('#ifdef _MSC_VER','#if defined(_MSC_VER) || defined(__MINGW32__)').replace('if (data->buffer) free(data->buffer);','''#if defined(_MSC_VER) || defined(__MINGW32__)
  if (data->buffer) _aligned_free(data->buffer);
#else
  if (data->buffer) free(data->buffer);
#endif''')
 p.write_text(s)
