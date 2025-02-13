import matplotlib.pyplot as plt

filename = 'node_coords.csv'

x_vals = []
y_vals = []
z_vals = []

with open(filename, 'r') as file:
    for line in file:
        if line.startswith("%"):
            continue
        values = line.split(",")
        if float(values[1]) < 2:
            continue
        if len(values) >= 3:
            x_vals.append(float(values[0]))
            y_vals.append(float(values[1]))
            z_vals.append(float(values[2]))

fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')
ax.scatter(x_vals, y_vals, z_vals, c=z_vals, cmap='viridis', marker='o')
ax.set_xlabel('X')
ax.set_ylabel('Y')
ax.set_zlabel('Z')
ax.set_title('3D Scatter Plot of Coordinates')

plt.show()
