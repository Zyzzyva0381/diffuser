import numpy as np
from scipy.spatial import ConvexHull

# 读取CSV文件中的三维点集
# 假设你的 CSV 文件名是 'points.csv'，且第一行是列名（X,Y,Z）
points = np.genfromtxt('node_coords.csv', delimiter=',', skip_header=1, comments='#')

# 计算凸包
hull = ConvexHull(points)


# 函数：检查一个点是否在凸包内
def point_in_hull(point, hull):
    from scipy.spatial import Delaunay
    # 使用 Delaunay 三角剖分判断点是否在凸包内
    delaunay = Delaunay(hull.points[hull.vertices])
    return delaunay.find_simplex(point) >= 0


# 随机生成点，直到它们位于凸包内
def generate_random_points_in_hull(hull, n_points):
    random_points = []
    while len(random_points) < n_points:
        # 生成随机点，范围在凸包的最小边界和最大边界之间
        x_min, x_max = np.min(hull.points[:, 0]), np.max(hull.points[:, 0])
        y_min, y_max = np.min(hull.points[:, 1]), np.max(hull.points[:, 1])
        z_min, z_max = np.min(hull.points[:, 2]), np.max(hull.points[:, 2])

        random_point = np.random.uniform([x_min, y_min, z_min], [x_max, y_max, z_max], 3)

        # 判断随机点是否在凸包内
        if point_in_hull(random_point, hull):
            random_points.append(random_point)

    return np.array(random_points)


# 生成 10 个随机点
n_points = 50
random_points = generate_random_points_in_hull(hull, n_points)
print(random_points)

np.savetxt('random_points.csv', random_points, delimiter=',', header='X,Y,Z', comments='')
