import numpy as np
from scipy.spatial import ConvexHull
import mph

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
        # x_min, x_max = np.min(hull.points[:, 0]), np.max(hull.points[:, 0])
        # y_min, y_max = np.min(hull.points[:, 1]), np.max(hull.points[:, 1])
        # z_min, z_max = np.min(hull.points[:, 2]), np.max(hull.points[:, 2])
        x_min, x_max = 0.4, 4.4
        y_min, y_max = 0.3, 3.7
        z_min, z_max = 0.5, 2.0

        random_point = np.random.uniform([x_min, y_min, z_min], [x_max, y_max, z_max], 3)

        # 判断随机点是否在凸包内
        if point_in_hull(random_point, hull):
            random_points.append(random_point)

    return np.array(random_points)


# 生成 10 个随机点
n_points = 20
random_points = generate_random_points_in_hull(hull, n_points)
print(random_points)

np.savetxt('random_points.csv', random_points, delimiter=',', header='% X,Y,Z', comments='')

client = mph.start(cores=None, version="6.1")
raw_model = client.load("acoustics_of_a_room.mph")
model = raw_model.java
geo_name = "geom1"

for _count in range(len(random_points)):
    model.geom(geo_name).feature().create(f"pnt{_count}", f"Block")
    model.geom(geo_name).feature(f"pnt{_count}").set("pos", list(map(str, random_points[_count])))
    model.geom(geo_name).feature(f"pnt{_count}").set("size", ["0.01", "0.01", "0.01"])

model.geom(geo_name).feature().create("diff", "Difference")
model.geom(geo_name).feature("diff").selection("input").set("imp1")
block_list = [f"pnt{i}" for i in range(len(random_points))]
model.geom(geo_name).feature("diff").selection("input2").set(block_list)
model.geom(geo_name).run("fin")

model.save("_points_visualizer")
