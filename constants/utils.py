import numpy as np

'''
conversion from degree to radians: 
[deg] = deg_to_rad [rad]
'''
deg_to_rad = 2 * np.pi / 360
rad_to_deg = 1/deg_to_rad
default_log_base = 10
default_axis_scale = 'lin'

default_font_size = 8
default_label_format = 'f'

colorbar_shrink_value = 0.2
colorbar_aspect_value = 10

default_clip_on = True

default_head_length = 0.5
default_shaft_length = 1
default_legend_arrow_length = 0.1
default_head_over_shaft_length = 0.2
default_legend_text_arrow_space = 0.1
default_head_angle = 30
# the default value of the arrow length such that arrows with lengths below this value will not be plotted
default_threshold_arrow_length = 1e-4
default_small_threshold = 1e-6

default_n_colorbar_axes = 1

default_tick_length = 0.1
default_minor_tick_length = 0.01
default_tick_label_pad = 0.1
default_line_width = 0.1
default_tick_label_angle = 0

default_z_order = 0
high_z_order = 100

default_scale_factor = 1

default_color = 'black'
default_face_color = 'red'
default_line_style = '-'
default_alpha = 1

default_column_name = 'f'

default_legend_location = 'center'
default_legend_position = [0.5] * 2

default_axis_position = [0]*2
default_axis_size = [1]*2
default_axis_position_size = [default_axis_position[0],
                              default_axis_position[1], default_axis_size[0], default_axis_size[1]]

default_interpolation_layer_threshold = 1e-3

default_date_format = "%Y-%m-%d %H:%M:%S.%f"

# default number of digits used, for example, to print out floating-point numbers
default_n_digits = 1


# default tick steps 
default_tick_steps = [1, 5]

# default tick scale
default_tick_scale = 'lin'

# default logarithmic base to be used for ticks
default_tick_log_base = 10

# default maximal number of bins to be used for ticks
default_tick_n_bins = 3

# default value for pruning top and botto ticks
default_tick_prune = None

# default axis to be given to graphical modules
default_axis = None

# the 3 edges of a triangle, expressed as index pairs for the 3 vertices
triangle_edge_pairs = [(0,1), (0,2), (1,2)]

# the 6 edges of a tetrahedron, expressed as index pairs for the 4 vertices
tetrahedron_edge_pairs = [(0,1), (0,2), (1,2), (0,3), (1,3), (2,3)]

# default values of column labels for vector field

default_x_column_label = ':0'
default_y_column_label = ':1'
default_z_column_label = ':2'

default_column_labels = [default_x_column_label, default_y_column_label, default_z_column_label]

# small number used for axes
epsilon_axes = 5e-2
