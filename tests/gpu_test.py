
import pytest
import torch


@pytest.mark.gpu
def test_cuda_available():
    if not torch.cuda.is_available():
        pytest.skip("CUDA GPU is not available")

    assert torch.cuda.is_available()


@pytest.mark.gpu
def test_gpu_device():
    if not torch.cuda.is_available():
        pytest.skip("CUDA GPU is not available")

    device_name = torch.cuda.get_device_name(0)

    assert "A100" in device_name


@pytest.mark.gpu
def test_cuda_tensor_computation():
    if not torch.cuda.is_available():
        pytest.skip("CUDA GPU is not available")

    x = torch.tensor([1.0, 2.0, 3.0], device="cuda")
    y = x * 2

    assert torch.equal(
        y.cpu(),
        torch.tensor([2.0, 4.0, 6.0])
    )
