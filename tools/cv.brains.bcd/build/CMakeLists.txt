cmake_minimum_required(VERSION 3.20)
project(BCDLocal LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 17)
find_package(ITK REQUIRED)
include(${ITK_USE_FILE})
configure_file(BRAINSCommonLib/BRAINSCommonLib.h.in BRAINSCommonLib.h)
add_executable(BCD main.cxx
 src/landmarksConstellationCommon.cxx src/landmarkIO.cxx src/landmarksConstellationDetector.cxx
 src/TrimForegroundInDirection.cxx src/LLSModel.cxx src/PrepareOutputImages.cxx
 src/BRAINSConstellationDetectorPrimary.cxx src/landmarksConstellationDetectorCompute.cxx
 BRAINSCommonLib/itkOrthogonalize3DRotationMatrix.cxx BRAINSCommonLib/BRAINSThreadControl.cxx
 BRAINSCommonLib/GenericTransformImage.cxx BRAINSCommonLib/Slicer3LandmarkIO.cxx
 BRAINSCommonLib/Slicer3LandmarkWeightIO.cxx)
target_include_directories(BCD PRIVATE ${CMAKE_CURRENT_BINARY_DIR} ${CMAKE_CURRENT_SOURCE_DIR} BRAINSCommonLib src)
target_link_libraries(BCD PRIVATE ${ITK_LIBRARIES})
if(MINGW)
 target_compile_options(BCD PRIVATE -Wa,-mbig-obj -Wno-template-body -Wno-deprecated-declarations -ffunction-sections -fdata-sections)
 target_link_options(BCD PRIVATE -Wl,--gc-sections -s -static-libgcc -static-libstdc++)
endif()
