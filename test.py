import numpy as np

def batch_normalization(x, gamma=1.0, beta=0.0, epsilon=1e-7):
    mu = np.mean(x)
    sigma2 = np.var(x)
    x_hat = (x - mu) / np.sqrt(sigma2 + epsilon)
    y = gamma * x_hat + beta
    return y

# Test
x = np.array([1, 2, 3, 4, 5])
gamma = 2.0
beta = 1.0
y = batch_normalization(x, gamma, beta)
print("Dữ liệu sau chuẩn hóa:", y)
