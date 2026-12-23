#include "BRAINSConstellationDetectorPrimary.h"
#include "itkNiftiImageIOFactory.h"
#include "itkNrrdImageIOFactory.h"
#include "itkPNGImageIOFactory.h"
#include "itkMultiThreaderBase.h"
int main(int argc,char **argv) {
  if(argc!=5){std::cerr<<"expected T1.nii.gz T1.mdl LLS.h5 points.fcsv";return 2;}
  try {
    itk::MultiThreaderBase::SetGlobalDefaultNumberOfThreads(4);
    itk::NiftiImageIOFactory::RegisterOneFactory();
    itk::NrrdImageIOFactory::RegisterOneFactory();
    itk::PNGImageIOFactory::RegisterOneFactory();
    BRAINSConstellationDetectorPrimary bcd;
    bcd.SetNumberOfWorkUnits(4);
    bcd.SetInputVolume(argv[1]);
    bcd.SetInputTemplateModel(argv[2]);
    bcd.SetLLSModel(argv[3]);
    bcd.SetOutputLandmarksInInputSpace(argv[4]);
    bcd.Compute();
  } catch (const itk::ExceptionObject & e) {std::cerr<<e;return 1;}
    catch (const std::exception & e) {std::cerr<<e.what();return 1;}
  return 0;
}
