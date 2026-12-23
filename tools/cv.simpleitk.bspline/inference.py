import numpy as np
import SimpleITK as sitk
from common import volume


def predict(op, jobs, here, out, deadline):
    sitk.ProcessObject.SetGlobalDefaultNumberOfThreads(4)
    image = sitk.Cast(volume(jobs['image']), sitk.sitkFloat32)
    if op == 'n4':
        mask = volume(jobs['mask'])
        if not mask.IsSameImageGeometryAs(image):
            raise ValueError('N4 requires aligned mask and image')
        m = sitk.GetArrayViewFromImage(mask)
        if not np.isin(m,[0,1]).all() or m.sum() < 32 or (sitk.GetArrayViewFromImage(image)[m==1] <= 0).any():
            raise ValueError('N4 requires binary ROI with positive signal')
        corrector = sitk.N4BiasFieldCorrectionImageFilter()
        corrector.SetMaximumNumberOfIterations([30,20])
        result = corrector.Execute(image, sitk.Cast(mask, sitk.sitkUInt8))
        params = dict(iterations=[30,20], mask_count=int(m.sum()))
    elif op == 'bspline':
        size = [round((n-1)*s)+1 for n,s in zip(image.GetSize(),image.GetSpacing())]
        if np.prod(size, dtype=float) > 128000000:
            raise ValueError('Excessive target grid')
        result = sitk.Resample(image, size, sitk.Transform(), sitk.sitkBSpline,
                               image.GetOrigin(), [1.]*3, image.GetDirection(), 0., sitk.sitkFloat32)
        params = dict(order=3, spacing_target_mm=1.)
    elif op == 'diffusion':
        step = min(0.03125, min(image.GetSpacing())/32)
        result = sitk.CurvatureAnisotropicDiffusion(image, timeStep=step, conductanceParameter=3., numberOfIterations=5)
        params = dict(iterations=5, time_step=step, conductance=3.)
    else:
        raise ValueError('Unknown filter')
    if not np.isfinite(sitk.GetArrayViewFromImage(result)).all():
        raise ValueError('Nonfinite filter output')
    sitk.WriteImage(result, str(out), True)
    return dict(shape_zyx=result.GetSize()[::-1],spacing_zyx_mm=result.GetSpacing()[::-1],
                origin_lps_mm=result.GetOrigin(),direction_lps=result.GetDirection(),params=params)
