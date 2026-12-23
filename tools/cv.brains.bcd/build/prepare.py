"""Prepare the upstream BCD CPU sources for a T1-only CLI on ITK 5.4."""
from pathlib import Path
import sys,shutil
base=Path(__file__).resolve().parent
src=Path(sys.argv[1]).resolve()
for f in ['BRAINSCommonLib','BRAINSConstellationDetector/src']:
 shutil.copytree(src/f,base/Path(f).name,dirs_exist_ok=True)
def edit(name,func):
 p=base/name
 text=func(p.read_text(encoding='utf8'))
 p.write_text('// Modified for the local single-volume ITK 5.4 build. See prepare.py.\n'+text,encoding='utf8')
def io(s):
 s=s[:s.index('  std::string              extension =')] + s[s.index('  {\n    using ReaderType = itk::ImageFileReader<TImage>;'):]
 s=s.replace('#include "itkGDCMSeriesFileNames.h"','').replace('#include "itkGDCMImageIO.h"','')
 return s
edit('BRAINSCommonLib/itkIO.h',io)
def detector(s):
 s=s.replace('#include <BRAINSFitHelper.h>','')
 return s[:s.index('  // START BRAINSFit alternative')]+'  if (!m_atlasVolume.empty()) throw std::runtime_error("No external atlas in this build");\n'+s[s.index('  /// END BRAINSFIT_ALTERNATIVE'):]
edit('src/landmarksConstellationDetector.cxx',detector)
edit('src/landmarksConstellationDetectorCompute.cxx',lambda s:s.replace('#include <BRAINSFitHelper.h>',''))
