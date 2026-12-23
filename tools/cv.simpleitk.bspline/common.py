from pathlib import Path
import json
import numpy as np


def save(out, data):
    Path(out).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf8')


def check_geo(job, shape, spacing=None):
    g = job['geometry']
    if not isinstance(g, dict):
        raise ValueError('Invalid geometry')
    if 'shape' in g and (list(shape) != g['shape'] or any(type(n) is not int for n in g['shape'])):
        raise ValueError('Incorrect spatial array shape')
    s = g.get('spacing_mm')
    if s is not None:
        if not isinstance(s, list) or len(s) != len(shape) or any(type(x) not in (float, int) or x <= 0 or not np.isfinite(x) for x in s):
            raise ValueError('Expected positive spacing per spatial dimension')
        if spacing is not None and not np.allclose(s, spacing, atol=1e-5, rtol=1e-5):
            raise ValueError('Spacing does not match header')
    return s


def read_rgb(job):
    from PIL import Image
    with Image.open(job['path']) as im:
        if im.format.lower() != job['fmt'] or getattr(im, 'n_frames', 1) != 1 or im.mode not in ('L','RGB'):
            raise ValueError('Use a single, 8-bit L or RGB PNG/JPEG frame')
        if min(im.size) < 32 or im.width*im.height > 40000000 or im.getexif().get(274, 1) != 1:
            raise ValueError('Unsupported image size or unapplied EXIF rotation')
        check_geo(job, (im.height, im.width))
        return im.convert('RGB')


def volume(job):
    import SimpleITK as sitk
    if not job['path'].lower().endswith(('.nii', '.nii.gz')):
        raise ValueError('Single-file NIfTI only')
    path = Path(job['path'])
    if str(path).isascii():
        img = sitk.ReadImage(str(path), imageIO='NiftiImageIO')
    else:
        # The worker owns its private, per-case working directory. NIfTI on
        # Windows may reject otherwise valid paths containing Unicode.
        import shutil
        import tempfile
        suffix = '.nii.gz' if path.name.lower().endswith('.nii.gz') else '.nii'
        with tempfile.NamedTemporaryFile(dir='.', suffix=suffix, delete=False) as tmp:
            staged = Path(tmp.name)
        try:
            shutil.copyfile(path, staged)
            img = sitk.ReadImage(staged.name, imageIO='NiftiImageIO')
        finally:
            staged.unlink(missing_ok=True)
    if img.GetDimension() != 3 or img.GetNumberOfComponentsPerPixel() != 1 or min(img.GetSize()) < 8:
        raise ValueError('Expected scalar 3-D volume')
    if not np.isfinite(sitk.GetArrayViewFromImage(img)).all() or min(img.GetSpacing()) <= 0:
        raise ValueError('Invalid image values or spacing')
    check_geo(job, img.GetSize()[::-1], img.GetSpacing()[::-1])
    for key, actual in [('origin_lps_mm', img.GetOrigin()), ('direction_lps', img.GetDirection())]:
        if key in job['geometry'] and not np.allclose(actual, job['geometry'][key], rtol=0, atol=1e-4):
            raise ValueError('Header mismatch: ' + key)
    return img
