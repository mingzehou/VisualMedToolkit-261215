# Windows CPU 构建记录

[原始代码](https://github.com/BRAINSia/BRAINSTools/tree/53c8ab292a19f5648865d3f269c68a3e98f13343)，ITK 5.4.5 提交 f51594ad88194a72cdc06a314dafff709fcdc2e9。Windows 11、MSYS2 UCRT64、GCC 16.2.0、Ninja、CMake 4.5.0、zlib。当前 bin 目录已经编好。

本地只替换命令行层，直接调用上游 BRAINSConstellationDetectorPrimary::Compute。prepare.py 从原树复制所需源码，删去本接口不用的外部图谱精配准分支和 DICOM 目录扫描，显式拒绝 atlas。patch_itk.py 让 GDCM 在 MinGW 下成对调用 Windows 对齐分配和释放函数。CLI 只收 T1、mdl、h5、输出 fcsv 四个位置参数。原始外部模型按上游 .sha512 复核。单独构建请复制本目录到短路径空工作区，避免把临时编译树加入交付。

本机源包及 SHA-256

- [ITK](https://codeload.github.com/InsightSoftwareConsortium/ITK/zip/refs/tags/v5.4.5)　e4f0605e2d991f1095a906a8cd7bddcdb7a7f4d8ada2c59f7cb5d8204becdc26
- [BRAINSTools](https://codeload.github.com/BRAINSia/BRAINSTools/zip/53c8ab292a19f5648865d3f269c68a3e98f13343)　e67910729aca75ad793604aa8932af948c2aec5bb8f3f940828a092ff7be3753

将上述两个 ZIP 的顶层文件夹解压到本工作区后，在 PowerShell 执行以下等效构建步骤。

```powershell
$env:PATH="C:\msys64\ucrt64\bin;"+$env:PATH
python patch_itk.py ITK-5.4.5
python prepare.py BRAINSTools-53c8ab292a19f5648865d3f269c68a3e98f13343
$mods="ITKIONIFTI ITKIONRRD ITKIOPNG ITKIOTransformInsightLegacy ITKIOTransformHDF5 ITKIOMeta ITKConnectedComponents ITKConvolution ITKDistanceMap ITKImageCompare ITKImageGrid ITKLabelMap ITKOptimizersv4 ITKRegistrationMethodsv4 ITKBinaryMathematicalMorphology ITKRegionGrowing ITKClassifiers ITKStatistics ITKSpatialObjects ITKThresholding ITKImageStatistics ITKImageIntensity ITKMathematicalMorphology ITKTransform ITKImageFeature ITKImageSources ITKReview ITKFFT ITKOptimizers ITKRegistrationCommon ITKIOTransformMatlab ITKImageFusion".Split(" ") | ForEach-Object {"-DModule_$_=ON"}
cmake -G Ninja -S ITK-5.4.5 -B itkb -DBUILD_TESTING=OFF -DITK_BUILD_DEFAULT_MODULES=OFF -DITK_BUILD_EXAMPLES=OFF -DBUILD_SHARED_LIBS=OFF -DCMAKE_BUILD_TYPE=Release '-DCMAKE_CXX_FLAGS_RELEASE=-O2 -DNDEBUG -Wa,-mbig-obj -Wno-template-body -Wno-deprecated-declarations' '-DCMAKE_C_FLAGS_RELEASE=-O2 -DNDEBUG' '-DCMAKE_POLICY_VERSION_MINIMUM=3.5' -DITK_USE_SYSTEM_ZLIB=ON -DITK_USE_SYSTEM_HDF5=OFF -DITK_USE_FFTWD=OFF -DITK_USE_FFTWF=OFF @mods
cmake --build itkb -j 8
cmake -S . -B bcdb -G Ninja "-DITK_DIR=$((Resolve-Path itkb).Path)" -DCMAKE_BUILD_TYPE=Release '-DCMAKE_CXX_FLAGS_RELEASE=-O2 -DNDEBUG'
cmake --build bcdb -j 3
```

产物 bcdb/BCD.exe 依赖 libz-1.dll 和 libwinpthread-1.dll。重编后字节可能不同，需在独立副本审查、重新固定摘要并复验。禁止直接跳过 config.json 校验。
