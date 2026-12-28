from matplotlib.collections import LineCollection
from matplotlib.patches import Polygon
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import os
import pandas as pd
from scipy.interpolate import griddata
from scipy.interpolate import interp1d
from scipy.interpolate import NearestNDInterpolator
from scipy.interpolate import RBFInterpolator
from skimage.measure import marching_cubes


import calculus.utils as cal
import constants.utils as const
# do not remove these: they are not used by graph.py but they are used by other modules calling graph.py - start
import graphics.color_bar as cb
import graphics.images as images
import input_output.utils as io
# do not remove these: they are not used by graph.py but they are used by other modules calling graph.py - end
import list.column_labels as clab
import list.utils as lis
import graphics.ticks as ti
import text.utils as text

# epsilon = 1e-6

'''
plot a three-dimensional axis
Input values:
    - 'ax': the axis where the plot will be made
    [to be conmpleted...]
'''


def plot_3d_axis(ax, origin, length, direction_id,
                 scale_factor=[1, 1, 1],
                 tick_length=[const.default_tick_length,
                              const.default_tick_length, const.default_tick_length],
                 line_width=const.default_line_width,
                 axis_label='',
                 axis_label_offset=[0, 0, 0],
                 tick_label_offset=0,
                 tick_label_format=const.default_label_format,
                 tick_label_angle=const.default_tick_label_angle,
                 font_size=const.default_font_size,
                 axis_origin=None,
                 n_minor_ticks=[None] * 3,
                 minor_tick_length=[const.default_minor_tick_length] * 3,
                 color='black',
                 z_order=const.default_z_order):

    dim = 3

    # if axis_origin has not been specified, set it equal to the origin of the interval of the axis
    if axis_origin is None:
        axis_origin = [0, 0] * dim

    # compute ticks
    ticks = ti.generate_ticks(
        origin[direction_id], origin[direction_id] + scale_factor[direction_id] * length[direction_id])

    # draw ticks
    tick_list = []
    for tick in ticks:

        tick_list.append([
            tick,
            text.float_to_latex(tick, tick_label_format)
        ])

    # plot the axis
    # axis_vector is the vector that contain the coordinate increment \vec{dr} which define the axis:

    if direction_id == 0:
        # plot an x axis

        axis_vector = []
        axis_vector.append([origin[direction_id], scale(
            origin[direction_id] + length[direction_id], origin[direction_id], scale_factor[direction_id])])

        axis_vector.append(
            [scale((origin[1] + length[1] * axis_origin[0][0]), origin[1], scale_factor[1])] * 2)
        axis_vector.append(
            [scale((origin[2] + length[2] * axis_origin[0][1]), origin[2], scale_factor[2])] * 2)

        ax.plot(axis_vector[0], axis_vector[1], axis_vector[2],
                color=color, linewidth=line_width, clip_on=False, zorder=z_order)

        for i in range(len(tick_list)):

            # plot major tick
            if (tick_list[i][0] >= origin[direction_id]) and (tick_list[i][0] <= origin[direction_id] + length[direction_id]):

                # the tick under consideration is within the axis interval -> plot its tick line and its tick label

                ti.plot_3d_tick(
                    ax, direction_id, tick_list[i][0], tick_list[i][
                        1], tick_length, tick_label_offset, tick_label_format, origin, length,
                    scale_factor=scale_factor,
                    axis_origin=axis_origin,
                    font_size=font_size,
                    z_order=z_order,
                    color=color,
                    line_width=line_width,
                    tick_label_angle=tick_label_angle
                )

            # plot minor ticks
            if (i < len(tick_list)-1) and (n_minor_ticks[direction_id] is not None):

                for minor_tick in np.linspace(tick_list[i][0], tick_list[i+1][0], n_minor_ticks[direction_id]+2):

                    if (minor_tick >= origin[direction_id]) and (minor_tick <= origin[direction_id] + length[direction_id]):
                        # the minor tick under consideration is within the axis interval -> plot its tick line and its tick label

                        ti.plot_3d_tick(
                            ax, direction_id, minor_tick, None, minor_tick_length, tick_label_offset, tick_label_format, origin, length,
                            scale_factor=scale_factor,
                            axis_origin=axis_origin,
                            font_size=font_size,
                            z_order=z_order,
                            color=color,
                            line_width=line_width,
                            tick_label_angle=tick_label_angle
                        )

        # plot the axis label
        ax.text(
            scale(origin[0] + length[0]/2, origin[0], scale_factor[0]),
            scale((origin[1] + length[1] * axis_origin[0][0]) -
                  axis_label_offset[0] * length[1], origin[1], scale_factor[1]),
            scale((origin[2] + length[2] * axis_origin[0][1]),
                  origin[2], scale_factor[2]),
            axis_label, fontsize=font_size, ha='center', va='center', zorder=z_order
        )

    elif direction_id == 1:
        # plot an y axis

        axis_vector = []
        axis_vector.append(
            [scale((origin[0] + length[0] * axis_origin[1][0]), origin[0], scale_factor[0])] * 2)

        axis_vector.append([origin[direction_id], scale(
            origin[direction_id] + length[direction_id], origin[direction_id], scale_factor[direction_id])])

        axis_vector.append(
            [scale((origin[2] + length[2] * axis_origin[1][1]), origin[2], scale_factor[2])] * 2)

        ax.plot(axis_vector[0], axis_vector[1], axis_vector[2],
                color=color, linewidth=line_width, clip_on=False, zorder=z_order)

        for i in range(len(tick_list)):

            # plot major tick
            if (tick_list[i][0] >= origin[direction_id]) and (tick_list[i][0] <= origin[direction_id] + length[direction_id]):
                # the major tick under consideration is within the axis interval -> plot its tick line and its tick label

                ti.plot_3d_tick(
                    ax, direction_id, tick_list[i][0], tick_list[i][
                        1], tick_length, tick_label_offset, tick_label_format, origin, length,
                    scale_factor=scale_factor,
                    axis_origin=axis_origin,
                    font_size=font_size,
                    z_order=z_order,
                    color=color,
                    line_width=line_width,
                    tick_label_angle=tick_label_angle
                )

            # plot minor ticks
            if (i < len(tick_list)-1) and (n_minor_ticks[direction_id] is not None):

                for minor_tick in np.linspace(tick_list[i][0], tick_list[i+1][0], n_minor_ticks[direction_id]+2):

                    if (minor_tick >= origin[direction_id]) and (minor_tick <= origin[direction_id] + length[direction_id]):
                        # the minor tick under consideration is within the axis interval -> plot its tick line and its tick label

                        ti.plot_3d_tick(
                            ax, direction_id, minor_tick, None, minor_tick_length, tick_label_offset, tick_label_format, origin, length,
                            scale_factor=scale_factor,
                            axis_origin=axis_origin,
                            font_size=font_size,
                            z_order=z_order,
                            color=color,
                            line_width=line_width,
                            tick_label_angle=tick_label_angle
                        )

        # plot the axis label
        ax.text(
            scale((origin[0] + length[0] * axis_origin[1][0]) -
                  axis_label_offset[1] * length[0], origin[0], scale_factor[0]),
            scale(origin[1] + length[1]/2, origin[1], scale_factor[1]),
            scale((origin[2] + length[2] * axis_origin[1][1]),
                  origin[2], scale_factor[2]),
            axis_label, fontsize=font_size, ha='center', va='center', zorder=z_order
        )

    if direction_id == 2:
        # plot a z axis

        axis_vector = []
        axis_vector.append(
            [scale((origin[0] + length[0] * axis_origin[2][0]), origin[0], scale_factor[0])] * 2)
        axis_vector.append(
            [scale((origin[1] + length[1] * axis_origin[2][1]), origin[1], scale_factor[1])] * 2)
        axis_vector.append([origin[direction_id], scale(
            origin[direction_id] + length[direction_id], origin[direction_id], scale_factor[direction_id])])

        ax.plot(axis_vector[0], axis_vector[1], axis_vector[2],
                color=color, linewidth=line_width, clip_on=False, zorder=z_order)

        for i in range(len(tick_list)):

            # plot major tick
            if (tick_list[i][0] >= origin[direction_id]) and (tick_list[i][0] <= origin[direction_id] + length[direction_id]):
                # the major tick under consideration is within the axis interval -> plot its tick line and its tick label

                ti.plot_3d_tick(
                    ax, direction_id, tick_list[i][0], tick_list[i][
                        1], tick_length, tick_label_offset, tick_label_format, origin, length,
                    scale_factor=scale_factor,
                    axis_origin=axis_origin,
                    font_size=font_size,
                    z_order=z_order,
                    color=color,
                    line_width=line_width,
                    tick_label_angle=tick_label_angle
                )

            # plot minor ticks
            if (i < len(tick_list)-1) and (n_minor_ticks[direction_id] is not None):

                for minor_tick in np.linspace(tick_list[i][0], tick_list[i+1][0], n_minor_ticks[direction_id]+2):

                    if (minor_tick >= origin[direction_id]) and (minor_tick <= origin[direction_id] + length[direction_id]):
                        # the minor tick under consideration is within the axis interval -> plot its tick line and its tick label

                        ti.plot_3d_tick(
                            ax, direction_id, minor_tick, None, minor_tick_length, tick_label_offset, tick_label_format, origin, length,
                            scale_factor=scale_factor,
                            axis_origin=axis_origin,
                            font_size=font_size,
                            z_order=z_order,
                            color=color,
                            line_width=line_width,
                            tick_label_angle=tick_label_angle
                        )

        # plot the axis label
        ax.text(
            scale((origin[0] + length[0] * axis_origin[2][0]) -
                  axis_label_offset[2] * length[0], origin[0], scale_factor[0]),
            scale((origin[1] + length[1] * axis_origin[2][1]) -
                  axis_label_offset[2] * length[1], origin[1], scale_factor[1]),
            scale(origin[2] + length[2]/2, origin[2], scale_factor[2]),
            axis_label, fontsize=font_size, ha='center', va='center', zorder=z_order
        )


def plot_3d_axis_custom_ticks(ax, r, l, direction, scale_factor, tick_list, tick_length, line_width, axis_label,
                              axis_label_offset, tick_label_offset, tick_label_format, font_size, z_order):
    if direction == "x":

        ax.plot([r[0], r[0] + scale_factor * l], [r[1], r[1]], [r[2], r[2]], color='black', linewidth=line_width,
                zorder=z_order)
        for tick in tick_list:
            ax.plot([tick[0], tick[0]], [r[1], r[1] + tick_length], [r[2], r[2]], color='black',
                    linewidth=line_width, zorder=z_order)  # x-axis line
            if tick_label_format != '':
                ax.text(tick[0], r[1] - tick_label_offset, r[2],
                        tick[1], fontsize=font_size, ha='center', va='center', zorder=10)

        ax.text(r[0] + scale_factor * l / 2, r[1] - axis_label_offset, r[2], axis_label, fontsize=font_size, ha='center',
                va='center', zorder=z_order)

    elif direction == "y":

        ax.plot([r[0], r[0]], [r[1], r[1] + scale_factor * l], [r[2], r[2]], color='black', linewidth=line_width,
                zorder=z_order)
        for tick in tick_list:
            ax.plot([r[0], r[0] + tick_length], [tick[0], tick[0]], [r[2], r[2]], color='black',
                    linewidth=line_width, zorder=z_order)  # x-axis line
            if tick_label_format != '':
                ax.text(r[0] - tick_label_offset, tick[0], r[2],
                        tick[1], fontsize=font_size, ha='center', va='center', zorder=10)

        ax.text(r[0] - axis_label_offset, r[1] + scale_factor * l / 2, r[2], axis_label, fontsize=font_size,
                ha='center', va='center', zorder=z_order)

    elif direction == "z":

        ax.plot([r[0], r[0]], [r[1], r[1]], [r[2], r[2] + scale_factor * l], color='black', linewidth=line_width,
                zorder=z_order)
        for tick in tick_list:
            ax.plot([r[0], r[0] + tick_length], [r[1], r[1]], [tick[0], tick[0]], color='black',
                    linewidth=line_width, zorder=z_order)  # x-axis line
            if tick_label_format != '':
                ax.text(r[0] - tick_label_offset, r[1], tick[0],
                        tick[1], fontsize=font_size,
                        ha='center', va='center',
                        zorder=10)

        ax.text(r[0] - axis_label_offset, r[1] - axis_label_offset, r[2] + scale_factor * l / 2, axis_label,
                fontsize=font_size, ha='center', va='center', zorder=z_order)


'''
plot a triad of 3d axes
Input values:
    * Mandatory
    * Optional
        - 'axis_origin': a list with three entries:
            ** : axis_origin[0][0] sets the y position of the x axis. If axis_origin[0][0] = 0, then the x axis will be located at the min of the values of the y axis. If axis_origin[0][0] = 1, then the x axis will be located at the max of the values of the y axis.
            ** : axis_origin[0][1] sets the z position of the x axis. If axis_origin[0][1] = 0, then the x axis will be located at the min of the values of the z axis. If axis_origin[0][1] = 1, then the x axis will be located at the max of the values of the z axis.
        - ...
        - 'colorbar_axis', 'colorbar_axis_offset': this positions a colorbar relative to the axes plotted by this method.  If 'colorbar_axis' is not None, the method will set the position of 'colorbar_axis' equal to the origin of the axes box width + 'colorbar_axis_offset', where 'colobar_axis_offset' is expressed in units of the[width, height] of the axes box width and height, respectively
'''


def plot_3d_axes(ax, origin, length,
                 scale_factor=[1] * 3,
                 axis_origin=None,
                 axis_label=[''] * 3,
                 axis_label_offset=[0] * 3,
                 tick_length=[const.default_tick_length] * 3,
                 tick_label_offset=[0] * 3,
                 tick_label_angle=[const.default_tick_label_angle] * 3,
                 margin=[0] * 3,
                 tick_label_format=[const.default_label_format,
                                    const.default_label_format, const.default_label_format],
                 font_size=[const.default_font_size] * 3,
                 line_width=[const.default_line_width,
                             const.default_line_width, const.default_line_width],
                 n_minor_ticks=[None] * 3,
                 minor_tick_length=[const.default_minor_tick_length] * 3,
                 plot_label=None,
                 plot_label_position=[0] * 2,
                 plot_label_font_size=const.default_font_size,
                 z_order=const.default_z_order,
                 colorbar_axis=None,
                 colorbar_axis_offset=[0] * 2):

    # if axis_origin has not been specified, set it equal to origin, the origin of the axes' values
    if axis_origin is None:
        axis_origin = [[0] * 2] * 3

    ax.set(
        xlim=[
            min(
                origin[0],
                (origin[0] + length[0] * axis_origin[1][0]),
                (origin[0] + length[0] * axis_origin[2][0])
            ),
            max(
                origin[0] + length[0] * (1 + margin[0]),
                (origin[0] + length[0] * axis_origin[1][0]),
                (origin[0] + length[0] * axis_origin[2][0])
            )],
        ylim=[
            min(
                origin[1],
                (origin[1] + length[1] * axis_origin[0][1]),
                (origin[1] + length[1] * axis_origin[2][1])
            ),
            max(
                origin[1] + length[1] * (1 + margin[1]),
                (origin[1] + length[1] * axis_origin[0][1]),
                (origin[1] + length[1] * axis_origin[2][1]),
            )],
        zlim=[min(
            origin[2],
            (origin[2] + length[2] * axis_origin[0][1]),
            (origin[2] + length[2] * axis_origin[1][1])
        ),
            max(
            origin[2] + length[2] * (1+margin[2]),
            (origin[2] + length[2] * axis_origin[0][1]),
            (origin[2] + length[2] * axis_origin[1][1])
        )
        ]
    )


    for i in range(3):

        plot_3d_axis(ax, origin, length, i,
                     scale_factor=scale_factor,
                     tick_length=tick_length,
                     line_width=line_width[i],
                     axis_label=axis_label[i],
                     axis_label_offset=axis_label_offset,
                     tick_label_offset=tick_label_offset[i],
                     tick_label_format=tick_label_format[i],
                     tick_label_angle=tick_label_angle[i],
                     font_size=font_size[i],
                     axis_origin=axis_origin,
                     n_minor_ticks=n_minor_ticks,
                     minor_tick_length=minor_tick_length,
                     z_order=z_order)

    if plot_label is not None:

        # plot_label_offset now means axes-relative coordinates (0–1)
        ax.text2D(plot_label_position[0],
                  plot_label_position[1],
                  f"${plot_label}$",
                  transform=ax.transAxes,
                  fontsize=plot_label_font_size,
                  ha='center',
                  va='center',
                  zorder=z_order)

    if colorbar_axis is not None:

        # Get axes position in figure coordinates
        ax_position_size = ax.get_position()

        # Get current colorbar size to preserve it
        colorbar_position_size = colorbar_axis.get_position()

        # Calculate position relative to axes bbox (not data coordinates)
        # For 3D plots, we use the 2D projection of the 3D axes
        colorbar_position = [
            ax_position_size.x0 +
            colorbar_axis_offset[0] * ax_position_size.width,
            ax_position_size.y0 +
            colorbar_axis_offset[1] * ax_position_size.height
        ]

        colorbar_axis.set_position(
            [colorbar_position[0], colorbar_position[1],
             colorbar_position_size.width, colorbar_position_size.height])


def plot_3d_axes_custom_ticks(ax, origin, lengths, scale_factors, tick_list, axis_labels, axis_label_offsets,
                              tick_lengths,
                              tick_label_offsets, tick_label_formats, font_size, z_order):
    plot_3d_axis_custom_ticks(ax, origin, lengths[0], "x", scale_factors[0], tick_list[0],
                              tick_lengths[0] * lengths[1] *
                              scale_factors[1], 0.3, axis_labels[0],
                              axis_label_offsets[0] *
                              lengths[1] * scale_factors[1],
                              tick_label_offsets[0] * lengths[1] *
                              scale_factors[1], tick_label_formats[0], font_size,
                              z_order)
    plot_3d_axis_custom_ticks(ax, origin, lengths[1], "y", scale_factors[1], tick_list[1],
                              tick_lengths[1] * lengths[0] *
                              scale_factors[0], 0.3, axis_labels[1],
                              axis_label_offsets[1] *
                              lengths[0] * scale_factors[0],
                              tick_label_offsets[1] * lengths[0] *
                              scale_factors[0], tick_label_formats[1], font_size,
                              z_order)
    plot_3d_axis_custom_ticks(ax, origin, lengths[2], "z", scale_factors[2], tick_list[2],
                              tick_lengths[2] * (lengths[0] * scale_factors[0] +
                                                 lengths[1] * scale_factors[1]) / 2,
                              0.3,
                              axis_labels[2],
                              axis_label_offsets[2] * (
        lengths[0] * scale_factors[0] + lengths[1] * scale_factors[1]) / 2,
        tick_label_offsets[2] * (
        lengths[0] * scale_factors[0] + lengths[1] * scale_factors[1]) / 2,
        tick_label_formats[2], font_size, z_order)


'''
plot an axis for a 2d plot
Input values:
    * Mandatory:
        - 'origin': a two-ple containing the x,y coordinates of the origin of the axis
        - 'length': a two-ple containing the x, y length of the origin of the axis
        - 'direction_id': 0 or 1: the direction id of the axis to be drawn, 0 for x axis, 1 for y axis
    * Optional: 
        - 'axis_label': the label of the axis, e..g, 'x'
        - 'z_order': the z-order of the axis
        - 'scale' [optional]: the scale of the axis, 'lin' or 'log'
        - 'log_base': the basis of the log for logarithmic axes
        - 'axis_origin' [optional]: the origin of the axis; for an 'y' axis, by varying axis_origin[0]  one shifts the y axis in the left-right direction of the plot, and similarly for axis_origin[1]
        - 'color': the color with which the axes will be drawn
        - 'axis_label_offset':  offset of the axis label with respect to the axis
        - 'tick_label_offset': offset of the ticks labels
        - 'tick_label_offset':  offset of the tick labels with respect to the axis
        - 'tick_length': length of ticks
        - 'tick_n_bins' (const.default_tick_n_bins): maximal number of intervals for ticks
        - 'tick_prune' (const.default_tick_prune): whether to prune extremal ticks, it can be 'lower', 'upper', 'both' or `None`
        - 'tick_steps' (const.default_tick_steps): multiples according to which ticks will be generated
        - 'n_minor_ticks' (None): number of minor ticks to be drawn between major ticks
        - 'tick_label_format': the format of the ticks label numbers, either floating point ('f') or exponential ('e')
        - 'tick_label_n_digits': number of digits with which tick labels will be displayed
        - 'minor_tick_length' [optional]: the lenght of minor ticks for logarithmic axes
        - 'clip_on': whether clipping on will be allowed for the axis
        - 'axis_label_angle': the rotation angle of the axis label
        - 'line_width': the ligne width of the axis and ticks
        - 'tick_label_angle': the angle of rotation for the labels of the ticks
        - 'font_size': the font size
'''

def plot_2d_axis(
    ax, origin, length, direction_id,
    axis_label=None,
    z_order=0,
    scale='lin',
    log_base=const.default_tick_log_base,
    axis_origin=[None]*2,
    color='black',
    axis_label_offset=[0]*2,
    tick_label_offset=[0]*2,
    tick_length=const.default_tick_length,
    tick_n_bins=const.default_tick_n_bins,
    tick_prune=const.default_tick_prune,
    tick_steps=const.default_tick_steps,
    n_minor_ticks=None,
    tick_label_format=const.default_label_format,
    tick_label_n_digits=const.default_n_digits,
    minor_tick_length=[const.default_minor_tick_length] * 2,
    clip_on=False,
    axis_label_angle=0,
    line_width=const.default_line_width,
    tick_label_angle=0,
    font_size=const.default_font_size
):

    dim = 2

    if scale == 'lin':
        # plot the axis in linear scale

        # if axis_origin has not been specified, set it equal to the origin of the interval of the axis
        if axis_origin == [None]*2:
            axis_origin = [0] * dim

        # compute ticks
        ticks = ti.generate_ticks(
            origin[direction_id], origin[direction_id] + length[direction_id],
            scale=scale,
            log_base=log_base,
            n_bins=tick_n_bins,
            prune=tick_prune,
            steps=tick_steps)

        # set ticks and tick labels
        tick_list = []
        for tick in ticks:

            tick_list.append([
                tick,
                text.float_to_latex(tick, tick_label_format, n_digits=tick_label_n_digits)
            ])

        if direction_id == 0:

            ax.plot(
                [origin[0], origin[0] + length[0]],
                [origin[1] + length[1] * axis_origin[0]] * dim,
                color=color, linewidth=line_width, zorder=z_order, clip_on=clip_on)

            for i in range(len(tick_list)):

                # plot major tick

                if (tick_list[i][0] >= origin[direction_id]) and (tick_list[i][0] <= origin[direction_id] + length[direction_id]):

                    ti.plot_2d_tick(ax, direction_id, tick_list[i][0], tick_list[i][1], tick_length, tick_label_offset, tick_label_format,
                                    origin, length, axis_origin, log_base, font_size, z_order, color, line_width, 'lin', tick_label_angle, clip_on=clip_on)

                # plot minor ticks
                if (i < len(tick_list)-1) and (n_minor_ticks is not None):

                    for minor_tick in np.linspace(tick_list[i][0], tick_list[i+1][0], n_minor_ticks+2):

                        if (minor_tick >= origin[direction_id]) and (minor_tick <= origin[direction_id] + length[direction_id]):
                            # the minor tick is within the axes limit -> plot it

                            ti.plot_2d_tick(ax, direction_id, minor_tick, None, minor_tick_length, tick_label_offset, tick_label_format, origin,
                                            length, axis_origin, log_base, font_size, z_order, color, line_width, 'lin', tick_label_angle, clip_on=clip_on)

            # plot the axis label
            if axis_label is not None:
                ax.text(origin[0] + length[0] / 2,
                        origin[1] + length[1] * axis_origin[0] -
                        axis_label_offset[0] * length[1],
                        rf'${axis_label}$', fontsize=font_size, ha='center', va='center', rotation=axis_label_angle, zorder=z_order, clip_on=clip_on)

        elif direction_id == 1:

            ax.plot(
                [origin[0] + length[0] * axis_origin[1]] * dim,
                [origin[1], origin[1] + length[1]],
                color=color, linewidth=line_width, zorder=z_order, clip_on=clip_on)

            for i in range(len(tick_list)):

                # plot major tick
                if (tick_list[i][0] >= origin[direction_id]) and (tick_list[i][0] <= origin[direction_id] + length[direction_id]):
                    # the tick under consideration is within the axis interval -> plot its tick line and its tick label

                    ti.plot_2d_tick(ax, direction_id, tick_list[i][0], tick_list[i][1], tick_length, tick_label_offset, tick_label_format,
                                    origin, length, axis_origin, log_base, font_size, z_order, color, line_width, 'lin', tick_label_angle, clip_on=clip_on)

                # plot minor ticks
                if (i < len(tick_list)-1) and (n_minor_ticks is not None):

                    for minor_tick in np.linspace(tick_list[i][0], tick_list[i+1][0], n_minor_ticks + 2):

                        if (minor_tick >= origin[direction_id]) and (minor_tick <= origin[direction_id] + length[direction_id]):
                            # the minor tick is within the axes limit -> plot it

                            ti.plot_2d_tick(ax, direction_id, minor_tick, None, minor_tick_length, tick_label_offset, tick_label_format, origin,
                                            length, axis_origin, log_base, font_size, z_order, color, line_width, 'lin', tick_label_angle, clip_on=clip_on)

            # plot the axis label
            if axis_label is not None:
                ax.text(origin[0] + length[0] * axis_origin[1] - axis_label_offset[1] * length[0],
                        origin[1] + length[1] / 2,
                        rf'${axis_label}$',
                        fontsize=font_size, ha='center', va='center',
                        rotation=axis_label_angle, zorder=z_order, clip_on=clip_on)

    elif scale == 'log':
        # plot the axis in log scale

        # if axis_origin has not been specified, set it equal to the origin of the interval of the axis
        if axis_origin is None:
            axis_origin = [0] * dim

        # compute ticks
        ticks = ti.generate_ticks(
            origin[direction_id], origin[direction_id] + length[direction_id],
            scale='log', log_base=log_base)

        # set ticks and tick labels
        tick_list = []
        for tick in ticks:

            tick_list.append([
                tick,
                text.float_to_latex(log_base**tick, tick_label_format, n_digits=tick_label_n_digits)
            ])

        if direction_id == 0:

            # this counter is used to count the number of ticks which will fall within the boundaries of the axis, and that thus will be plotted
            n_plotted_ticks = 0

            # plot the ticks
            for j in range(len(tick_list)):

                # plot the major tick
                if (tick_list[j][0] > np.emath.logn(log_base, origin[0])) and (tick_list[j][0] < np.emath.logn(log_base, origin[0] + length[0])):
                    # if the tick falls within the boundaries of the axis, plot it

                    ti.plot_2d_tick(ax, direction_id, tick_list[j][0], tick_list[j][1], tick_length, tick_label_offset, tick_label_format,
                                    origin, length,
                                    axis_origin=axis_origin,
                                    log_base=log_base,
                                    font_size=font_size,
                                    z_order=z_order,
                                    color=color,
                                    line_width=line_width,
                                    scale='log'
                                    )

                    n_plotted_ticks += 1

                # plot the minor ticks
                for i in range(log_base-1):

                    minor_tick = np.emath.logn(
                        log_base, log_base**(tick_list[j][0]-1) * (i+1))

                    if (minor_tick > np.emath.logn(log_base, origin[0])) and (minor_tick < np.emath.logn(log_base, origin[0] + length[0])):
                        # if the tick falls within the boundaries of the axis, plot it

                        ax.plot(
                            [minor_tick] * 2,
                            [np.emath.logn(
                                log_base, abs(origin[1] + length[1] * axis_origin[0])),
                                np.emath.logn(
                                log_base, abs(origin[1] + length[1] * axis_origin[0])) + minor_tick_length[direction_id] * np.emath.logn(log_base, (origin[1] + length[1])/origin[1])],
                            color=color, linewidth=line_width,
                            zorder=0)

            if n_plotted_ticks == 0:
                # no ticks have been plotted: plot an extra tick that is the closest, among the ticks in  ticks_list, to the mid value of the axis values to plot at least one tick

                extra_tick = lis.closest_element([tick_list[i][0] for i in range(len(tick_list))],
                                                 (np.emath.logn(log_base, origin[0]) + np.emath.logn(log_base, origin[0] + length[0]))/2)
                tick_list.append([extra_tick,
                                  text.float_to_latex(
                                      log_base**extra_tick, tick_label_format, n_digits=tick_label_n_digits)
                                  ])

                ti.plot_2d_tick(ax, direction_id, tick_list[-1][0], tick_list[-1][1], tick_length, tick_label_offset, tick_label_format,
                                origin, length,
                                axis_origin=axis_origin,
                                log_base=log_base,
                                font_size=font_size,
                                z_order=z_order,
                                color=color,
                                line_width=line_width,
                                scale='log'
                                )

                if (tick_list[-1][0] < (np.emath.logn(log_base, origin[0]) + np.emath.logn(log_base, origin[0] + length[0]))/2):
                    # the added extra tick is at the lower end of the axis -> set the min of the axis equal to the extra tick so that the extra tick will be shown on the plot, and the max of the axis is the ordinary np.emath.logn(log_base, origin[0] + length[0])

                    axis_min = tick_list[-1][0]
                    axis_max = np.emath.logn(log_base, origin[0] + length[0])

                else:
                    # the added extra tick is at the upper end of the axis -> set the max of the axis equal to the extra tick so that the extra tick will be shown on the plot, and the min of the axis is the ordinary np.emath.logn(log_base, origin[0])

                    axis_min = np.emath.logn(log_base, origin[0])
                    axis_max = tick_list[-1][0]

            else:
                # some ticks have been plotted -> set the boundaries of the axis equal to the ordinary boundaries np.emath.logn(log_base, origin[0]), np.emath.logn(log_base, origin[0] + length[0])

                axis_min = np.emath.logn(log_base, origin[0])
                axis_max = np.emath.logn(log_base, origin[0] + length[0])

            # plot the axis
            ax.plot([axis_min, axis_max], [np.emath.logn(
                log_base, abs(origin[1] + length[1] * axis_origin[0]))] * 2, color=color, linewidth=line_width, zorder=0)

            # plot the axis label
            if axis_label is not None:

                ax.text(
                    (np.emath.logn(
                        log_base, origin[0]) + np.emath.logn(log_base, origin[0] + length[0]))/2.0,
                    np.emath.logn(
                        log_base, abs(origin[1] + length[1] * axis_origin[0])) - np.emath.logn(
                        log_base, (origin[1] + length[1])/origin[1]) * axis_label_offset[0],
                    rf'${axis_label}$', fontsize=font_size, ha='center', va='center', rotation=axis_label_angle, zorder=0)

        elif direction_id == 1:

            # this counter is used to count the number of ticks which will fall within the boundaries of the axis, and that thus will be plotted
            n_plotted_ticks = 0

            # plot the ticks
            for j in range(len(tick_list)):

                # plot the major tick
                if (tick_list[j][0] > np.emath.logn(log_base, origin[1])) and (tick_list[j][0] < np.emath.logn(log_base, origin[1] + length[1])):
                    # if the tick falls within the boundaries of the axis, plot it

                    ti.plot_2d_tick(ax, direction_id, tick_list[j][0], tick_list[j][1], tick_length, tick_label_offset, tick_label_format,
                                    origin, length,
                                    axis_origin=axis_origin,
                                    log_base=log_base,
                                    font_size=font_size,
                                    z_order=z_order,
                                    color=color,
                                    line_width=line_width,
                                    scale='log')

                    n_plotted_ticks += 1

                # plot the minor ticks
                for i in range(log_base-1):

                    minor_tick = np.emath.logn(
                        log_base, log_base**(tick_list[j][0]-1) * (i+1))

                    if (minor_tick > np.emath.logn(log_base, origin[1])) and (minor_tick < np.emath.logn(log_base, origin[1] + length[1])):
                        # if the tick falls within the boundaries of the axis, plot it

                        ax.plot(
                            [np.emath.logn(
                                log_base, abs(origin[0] + length[0] * axis_origin[1])),
                                np.emath.logn(
                                log_base, abs(origin[0] + length[0] * axis_origin[1])) + minor_tick_length[direction_id] * np.emath.logn(log_base, (origin[0] + length[0])/origin[0])],
                            [minor_tick] * 2,
                            color=color, linewidth=line_width,
                            zorder=0)

            if n_plotted_ticks == 0:
                # no ticks have been plotted: plot an extra tick that is the closest, among the ticks in  ticks_list, to the mid value of the axis values to plot at least one tick

                extra_tick = lis.closest_element([tick_list[i][0] for i in range(len(tick_list))],
                                                 (np.emath.logn(log_base, origin[1]) + np.emath.logn(log_base, origin[1] + length[1]))/2)
                tick_list.append([extra_tick,
                                  text.float_to_latex(
                                      log_base**extra_tick, tick_label_format, n_digits=tick_label_n_digits)
                                  ])

                ti.plot_2d_tick(ax, direction_id, tick_list[-1][0], tick_list[-1][1], tick_length, tick_label_offset, tick_label_format,
                                origin, length,
                                axis_origin=axis_origin,
                                log_base=log_base,
                                font_size=font_size,
                                z_order=z_order,
                                color=color,
                                line_width=line_width,
                                scale='log'
                                )

                if (tick_list[-1][0] < (np.emath.logn(log_base, origin[1]) + np.emath.logn(log_base, origin[1] + length[1]))/2):
                    # the added extra tick is at the lower end of the axis -> set the min of the axis equal to the extra tick so that the extra tick will be shown on the plot, and the max of the axis is the ordinary np.emath.logn(log_base, origin[0] + length[0])

                    axis_min = tick_list[-1][0]
                    axis_max = np.emath.logn(log_base, origin[1] + length[1])

                else:
                    # the added extra tick is at the upper end of the axis -> set the max of the axis equal to the extra tick so that the extra tick will be shown on the plot, and the min of the axis is the ordinary np.emath.logn(log_base, origin[0])

                    axis_min = np.emath.logn(log_base, origin[1])
                    axis_max = tick_list[-1][0]

            else:
                # some ticks have been plotted -> set the boundaries of the axis equal to the ordinary boundaries np.emath.logn(log_base, origin[0]), np.emath.logn(log_base, origin[0] + length[0])

                axis_min = np.emath.logn(log_base, origin[1])
                axis_max = np.emath.logn(log_base, origin[1] + length[1])

            # plot the axis
            ax.plot([np.emath.logn(
                log_base, abs(origin[0] + length[0] * axis_origin[1]))] * 2,
                [axis_min, axis_max], color=color, linewidth=line_width, zorder=0)

            # plot the  axis label
            if axis_label is not None:

                ax.text(np.emath.logn(
                        log_base, abs(origin[0] + length[0] * axis_origin[1])) - np.emath.logn(
                        log_base, (origin[0] + length[0])/origin[0]) * axis_label_offset[1],
                        (np.emath.logn(
                            log_base, origin[1]) + np.emath.logn(log_base, origin[1] + length[1]))/2.0,
                        rf'${axis_label}$', fontsize=font_size, ha='center', va='center', rotation=axis_label_angle, zorder=0)


def set_inside_disk(X, Y, cr, r, grid, value):

    # Compute the distance from the center
    distance_from_center = np.sqrt((X - cr[0]) ** 2 + (Y - cr[1]) ** 2)

    # Create a mask where the distance from cr is less than r
    mask = distance_from_center < r
    # This removes the surface in the disk
    grid[mask] = value


'''


set the values of a grid of points on the xy plane to a value for points which lie in an ellipse

Input values:
    - 'X', 'Y': x and y values
    - 'c' center of the ellipse
    - 'a', 'b', semi-major and semi-minor axis of the ellipse
    - 'phi': rotation angle of the ellipse with respect to its left focal point
    - 'values': the values of the grid, it has the same structure as X and Y
    - 'value_to_set': the value to be set in the ellipse
'''


def set_inside_ellipse(X, Y, c, a, b, phi, values, value_to_set):
    # left focal point of the ellipse
    focus = np.subtract(c, [np.sqrt(a ** 2 - b ** 2), 0, 0])[:2]

    R_X, R_Y = [], []
    for i in range(len(X)):
        R_X.append([])
        R_Y.append([])
        for j in range(len(X[i])):
            r = np.dot(R_2d(-phi), [X[i, j] - focus[0], Y[i, j] - focus[1]])
            R_X[i].append(r[0])
            R_Y[i].append(r[1])

    R_c = [np.sqrt(a ** 2 - b ** 2), 0]

    R_X = np.array(R_X)
    R_Y = np.array(R_Y)

    # Create a mask to tell whether the point lies in the ellipse or not
    mask = ((R_X - R_c[0]) / a) ** 2 + ((R_Y - R_c[1]) / b) ** 2 < 1
    # This removes the surface in the disk
    values[mask] = value_to_set


# set the values of 'grid' to ;value' outside the disk centered at cr and with radius r, in such a way that they are not plotted and the region outside the disk is left blank
def set_outside_disk(X, Y, cr, r, grid, value):
    # Compute the distance from the center
    distance_from_center = np.sqrt((X - cr[0]) ** 2 + (Y - cr[1]) ** 2)

    # Create a mask where the distance from cr is less than r
    mask = distance_from_center > r
    # This removes the surface in the disk
    grid[mask] = value


'''
set the values of 'grid' to 'value' in the ring between two circles: a circle with radius 'r' and center 'cr' and a circle with radius 'R' and center 'cR'
Here 'X' and 'Y' are the grid values on the xy axis
'''

def set_in_ring(X, Y, cr, r, cR, R, grid, value):

    set_inside_disk(X, Y, cr, r, grid, value)
    set_outside_disk(X, Y, cR, R, grid, value)


def create_3d_disk(center, radius, num_points, color):
    theta = np.linspace(0, 2 * np.pi, num_points)
    x = center[0] + radius * np.cos(theta)
    y = center[1] + radius * np.sin(theta)
    z = np.full_like(x, center[2])  # Keep z constant
    points = [list(zip(x, y, z))]
    return Poly3DCollection(points, color=color)


# the radius of the cone as a function of z
def rho_cone(z, r_A_cone, r_B_cone, z_A_cone, z_B_cone, L, h):

    return (h / L * (r_B_cone + (r_A_cone - r_B_cone) / (z_A_cone - z_B_cone) * (z - z_B_cone)))


# tabulate the coordinates of the cone surface and return them as a 3d vector
def tabulate_cone(z_A_cone, z_B_cone, r_A_cone, r_B_cone, cr, L, h):

    z_cone, theta_cone = np.mgrid[z_A_cone:z_B_cone:100j, 0:2 * (np.pi):100j]
    X_cone = cr[0] + rho_cone(z_cone, r_A_cone, r_B_cone,
                              z_A_cone, z_B_cone, L, h) * np.cos(theta_cone)
    Y_cone = cr[1] + rho_cone(z_cone, r_A_cone, r_B_cone,
                              z_A_cone, z_B_cone, L, h) * np.sin(theta_cone)
    Z_cone = cr[2] + z_cone

    return X_cone, Y_cone, Z_cone


# tabulate the coordinates of the cylinder surface and return them as a 3d vector
def tabulate_cylinder(z_top, z_bottom, r, cr, z_min, scale_factor):

    z_A, z_B = set_cylinder(r, z_top, z_bottom, z_min, scale_factor)

    z, theta = np.mgrid[z_A:z_B:100j, 0:2 * (np.pi):100j]
    X = cr[0] + r * np.cos(theta)
    Y = cr[1] + r * np.sin(theta)
    Z = cr[2] + z

    return X, Y, Z


'''
tabulate a surface from an analytical solution
- 'f': the analytical solution f(x, y)
- 'mins', 'maxs': limits of the rectangular region where 'f' will be tabulated
- 'n_bins': number of bins
- 'mask' [optional]: a mask defining a subdomain where the plot will be made. This can be generated, for example, with mask.flat_surface_mask_disk
Return values:
- 'X', 'Y', 'Z': the grids of x, y, and of the tabulated function z = f(x, y)
'''


def tabulate_analytical_surface(f, mins, maxs, n_bins, mask=None):

    X, Y = np.mgrid[mins[0]:maxs[0]:n_bins[0]
                    * 1j, mins[1]:maxs[1]:n_bins[1] * 1j]
    Z = f(X, Y)

    if mask is not None:
        X[~mask] = np.nan
        Y[~mask] = np.nan
        Z[~mask] = np.nan

    return X, Y, Z


'''
plot a surface given by an analytical expression
- 'ax': the axis where the plot will be made
- 'f': f(x, y): the function defining the surface
- 'mins': mins, maxs: limits of the rectangular region where the plot will be made
- 'n_bins': number of bins
- 'color': the color of the plotted surface
- 'z_order': the z-order of the plotted surface
- 'mask' [optional]: a mask defining a subdomain where the plot will be made, generated, for example, with mask.flat_surface_mask_disk

'''

def plot_analytical_surface(ax, f, mins, maxs, n_bins, color, alpha, z_order, mask=None):

    if mask is None:

        X, Y, Z = tabulate_analytical_surface(f, mins, maxs, n_bins)
        surface = ax.plot_surface(
            X, Y, Z, color=color, alpha=alpha, zorder=z_order)

    else:
        # Plot by keeping only the  triangles whose distance from cr is > r
        surface = ax.plot_trisurf(mask[1][0], mask[1][1], mask[1][2], triangles=mask[2], color=color, alpha=alpha,
                                  zorder=z_order, shade=True)
        surface.set_edgecolor('none')

    return surface


def gamma_x(t, mins, maxs, f, y):

    return [mins[0] + (maxs[0] - mins[0]) * t, y, f(mins[0] + (maxs[0] - mins[0]) * t, y)]

def gamma_y(t, mins, maxs, f, x):

    return [x, mins[0] + (maxs[0] - mins[0]) * t, f(x, mins[0] + (maxs[0] - mins[0]) * t)]


'''
plot the grid describing a surface given by an analytical expression
- 'ax': the axis where the plot will be made
- 'f': the analytical expression for the surface f(x, y)
- 'mins', 'maxs': limits of the rectangular region where 'f' will be plotted
- 'color': the color of the gird
- 'z_order': the z-order of the grid
- 'mask': a mask which defines a region where the grid will not be plotted. The mask may be genereated with mask.grid_mask_disk
Return vallues:
- 'curves': a list containig the curves of the grid
'''


def plot_analytical_grid(ax, f, mins, maxs, n_curves, n_bins, color, line_width, z_order, mask):

    X = np.mgrid[mins[0]:maxs[0]:n_curves[0] * 1j]
    Y = np.mgrid[mins[1]:maxs[1]:n_curves[1] * 1j]

    curves = []

    for i in range(len(X)):
        # curve_mask = mask.curve_mask_disk(lambda t: gamma_y(t, mins, maxs, f, x), 0, 1, r, cr, n_bins_curve)

        # plot a curve which runs along the y axis
        curves.append(plot_analytical_curve(ax,
                                            lambda t: gamma_y(
                                                t, mins, maxs, f, X[i]),
                                            0, 1, n_bins, color, '', z_order, line_width,
                                            mask[0][i]
                                            ))

    for i in range(len(Y)):
        # plot a curve which runs along the x axis
        curves.append(plot_analytical_curve(ax,
                                            lambda t: gamma_x(
                                                t, mins, maxs, f, Y[i]),
                                            0, 1, n_bins, color, '', z_order, line_width,
                                            mask[1][i]
                                            ))

    return curves


'''
plot a point

Input values: 
    - 'ax': the axis where the point will be plotted
    - 'r': the point coordinates
    - 'color': the point color
    - 'point_size': the size of the point
    - 'legend': the legend of the point
    - 'z_order': the z_order of the point

Return values:
    - 'point': the point
'''


def plot_point(ax, r, color, point_size, legend, legend_position, legend_font_size, z_order):
    point = ax.plot(r[0], r[1], r[2], 'o', color=color,
                    zorder=z_order, label=legend, markersize=point_size)
    legend = ax.legend(handles=[ax.lines[-1]], loc="upper left",
                       bbox_to_anchor=(
                           legend_position[0], legend_position[1]), frameon=False,
                       fontsize=legend_font_size)
    ax.add_artist(legend)

    return point, legend


'''
tabulate a curve

Input values: 
    - 'f': the analytical function desccribing the curve: f(t) = (x(t), y(t), z(t))
    - 't_min', 't_max', the minimum and maximum values of the curve parameter t
    - 'n_bins': the nunber of bins in which the interval[t_min, t_max] will be divided

Return values:
- the tables of the coordinates[x, y, z] of the curve
'''


def tabulate_analytical_curve(f, t_min, t_max, n_bins, mask=None):
    t = np.mgrid[t_min:t_max:n_bins * 1j]

    X, Y, Z = [], [], []

    for tau in t:
        X.append(f(tau)[0])
        Y.append(f(tau)[1])
        Z.append(f(tau)[2])

    X = np.array(X)
    Y = np.array(Y)
    Z = np.array(Z)

    if mask is not None:
        X[~mask] = np.nan
        Y[~mask] = np.nan
        Z[~mask] = np.nan

    return X, Y, Z, t


'''
tabulate a two-dimensional curve
Input values: 
    - 'f': the analytical function desccribing the curve: f(t) = (x(t), y(t))
    - 't_min', 't_max', the minimum and maximum values of the curve parameter t
    - 'n_bins': the nunber of bins in which the interval[t_min, t_max] will be divided

Return values:
    - the tables of the coordinates [x, y] of the curve, and of the curvilinear coordinate t

'''


def tabulate_analytical_curve_2d(f, t_min, t_max, n_bins):

    t = np.mgrid[t_min:t_max:n_bins * 1j]

    X, Y = [], []

    for tau in t:
        X.append(f(tau)[0])
        Y.append(f(tau)[1])

    X = np.array(X)
    Y = np.array(Y)

    return X, Y, t


'''
plot a curve defined by an analytical function

Input values: 
    - 'ax': the axes where the plot will be made
    - 'f': the parametric function f(t) = (x(t), y(t), z(t)) of the curve
    - 't_min', 't_max', the minimum and maximum values of the curve parameter t
    - 'n_bins': the nunber of bins in which the interval will be divided
    - 'color': the color of the curve
    - 'z_order': the z-order of the curve
    - 'line_width': the linewidth of the curve
Return values:
    - the plotted curve
'''


def plot_analytical_curve(ax, f, t_min, t_max, n_bins, color, legend, z_order, line_width, mask=None, style=None, alpha=None):
    X, Y, Z, t = tabulate_analytical_curve(f, t_min, t_max, n_bins, mask)
    if style is None:
        curve = ax.plot(X, Y, Z, color=color, zorder=z_order,
                        linewidth=line_width, label=legend, alpha=alpha)
    else:
        curve = ax.plot(X, Y, Z, color=color, zorder=z_order,
                        linewidth=line_width, label=legend, linestyle=style, alpha=alpha)

    return curve


'''
plot a two-dimensional curve defined by an analytical function
Input values: 
    * Mandatory:
        - 'ax': the axes where the plot will be made
        - 'f': the parametric function f(t) = (x(t), y(t), z(t)) of the curve
        - 't_min', 't_max', the minimum and maximum values of the curve parameter t
        - 'n_bins': the nunber of bins in which the interval will be divided
    * Optional: 
        - 'color': the color of the curve
        - 'z_order': the z-order of the curve
        - 'line_width': the linewidth of the curve
        - 'style': the linestyle of the curve
        - 'alpha': the transparency of the curve
        - 'clip_on': whether the curve should be clipped if it falls outside the domain defined by the axes
        - 'dashes': the type of dah with which the curve will be plotted

Return values:
    - the plotted curve
'''


def plot_analytical_curve_2d(ax, f, t_min, t_max, n_bins,
                             color=const.default_color,
                             legend='',
                             z_order=const.default_z_order,
                             line_width=const.default_line_width,
                             style=None,
                             alpha=const.default_alpha,
                             clip_on=False,
                             dashes=None
                             ):

    X, Y, _ = tabulate_analytical_curve_2d(f, t_min, t_max, n_bins)

    if style is None:

        curve = ax.plot(X, Y,
                        color=color,
                        zorder=z_order,
                        linewidth=line_width,
                        label=legend,
                        alpha=alpha,
                        clip_on=clip_on)

    else:

        curve = ax.plot(X, Y,
                        color=color,
                        zorder=z_order,
                        linewidth=line_width,
                        label=legend,
                        linestyle=style,
                        alpha=alpha,
                        clip_on=clip_on)

    # Apply custom dashes if provided
    if dashes is not None:
        curve[0].set_dashes(dashes)

    return curve


def plot_analytical_curve_with_legend(ax, f, t_min, t_max, n_bins, color, label, legend_position, label_font_size,
                                      z_order, line_width, style=None):
    curve = plot_analytical_curve(
        ax, f, t_min, t_max, n_bins, color, label, z_order, line_width, None, style)
    legend = ax.legend(handles=[ax.lines[-1]], loc="upper left",
                       bbox_to_anchor=(
                           legend_position[0], legend_position[1]), frameon=False,
                       fontsize=label_font_size)
    ax.add_artist(legend)

    return curve, legend


'''
plot an analytical curve by loading the symbol of its legend from a pdf file
- 'ax': the axes where the plot will be made
- 'f': the parametric function f(t) = x(t) of the curve
- 't_min', 't_max', the minimum and maximum values of the curve parameter t
- 'n_bins': the number of bins in which the interval['t_min', 't_max'] will be divided
- 'color': the color of the curve
- 'legend': the name of the symbol which will be loaded from the pdf file
- 'legend_position': the position of the legend of the curve
- 'z_order': the z-order of the curve
- 'line_width': the linewidth of the curve
- 'zoom': the zoom factor of the image loaded from pdf file(it sets the image size)
- 'dpi': the dpi of the image loaded from pdf file(it sets the image resolution)

'''


def plot_analytical_curve_with_legend_pdf_image(ax, f, t_min, t_max, n_bins, color, legend, legend_position,
                                                z_order, line_width, zoom, box_alignment, dpi,
                                                style=None,
                                                path=''):

    plot_analytical_curve_with_legend(
        ax, f, t_min, t_max, n_bins, color, r' ', legend_position, 0, z_order, line_width, style)

    images.import_image(os.path.join(path, legend + '.pdf'),
                        zoom, legend_position, box_alignment, dpi, ax)


'''
tabulate a circle:
- 'r' circle radius
- 'c_r' circle center
Return values:
- 'X', 'Y', grid of the points describing the circle

'''


def tabulate_cicle(r, cr):
    theta = np.mgrid[0:2 * (np.pi):100j]
    X = cr[0] + r * np.cos(theta)
    Y = cr[1] + r * np.sin(theta)

    return X, Y


'''
tabulate a line
- 'p_start', 'p_end': coordinates of the start and end points
Return values:
- 'X', 'Y', grid of the points describing the line
'''


def tabulate_line(p_start, p_end):
    t = np.mgrid[0:1:100j]
    X = p_start[0] + (p_end[0] - p_start[0]) * t
    Y = p_start[1] + (p_end[1] - p_start[1]) * t

    return X, Y


# empties x, y and z panel of axis 'ax'
def empty_panes(ax):
    ax.xaxis.pane.fill = False  # Left pane
    ax.yaxis.pane.fill = False  # Right pane
    ax.zaxis.pane.fill = False  # Bottom pane


'''
draw the ticks of a colorbar
Input values:
    * Mantatory:
        - 'colorbar': the colorbar object whose ticks will be drawn
        - 'ticks': the list of ticks to be drawn
        - 'min': the minimal value of the colorbar axis
        - 'scale_factor': the scale factor of the colorbar axis
    * Optional:
        - 'font_size': the font size for the tick labels
        - 'tick_label_angle': the rotation angle of the tick labels
        - 'color': the color of the ticks
        - 'line_width': the line width of the ticks
        - 'z_order': the z order
        - 'tick_lengt': the length of the ticks, expressed in units of the colorbar width
        - 'tick_label_offset': offset of the tick labels, [tick_label_offset_x, tick_label_offset_y], expressed in units of the tick length and heigh, respectively
        - 'tick_label_format': numerical format with which the tick label is plotted, e.g., 'e', or 'f'
        - 'prune': if True, ticks and tick labels which overlap will be removed
'''


def set_colorbar_ticks(colorbar, ticks, min, scale_factor,
                       font_size=const.default_font_size,
                       tick_label_angle=0,
                       color='black',
                       line_width=const.default_line_width,
                       z_order=const.default_z_order,
                       tick_length=const.default_tick_length,
                       tick_label_offset=[0] * 2,
                       tick_label_format=const.default_label_format):

    # start_time = time.time()


    # remove the default colorbar ticks because I will be plotting the custom ones
    colorbar.ax.tick_params(axis='y', length=0, width=0, which='both')
    colorbar.ax.set_yticklabels([])

    latex_tick_labels = []
    tick_labels = []
    tick_lines = []

    # run through all ticks
    for i in range(len(ticks)):
        # for each tick

        if (ticks[i] >= colorbar.ax.get_ylim()[0]) and (ticks[i] <= colorbar.ax.get_ylim()[1]):
            # the tick under consideration is within the interval of the colorbar -> plot it

            # draw the tick line
            tick_lines.append(
                colorbar.ax.plot(
                    [colorbar.ax.get_xlim()[1], colorbar.ax.get_xlim()[1] + tick_length * (
                        colorbar.ax.get_xlim()[1] - colorbar.ax.get_xlim()[0])],           # x-coordinates
                    [ticks[i], ticks[i]],
                    color=color,
                    linewidth=line_width,
                    zorder=z_order,
                    clip_on=False)  # Don't clip if outside bounds
            )

            # generate the tick label
            latex_tick_labels.append(cal.to_latex_scientific(
                min + (ticks[i] - min) / scale_factor))


            # plot the tick labels
            # bottleneck - start
            tick_labels.append(
                colorbar.ax.text(
                    colorbar.ax.get_xlim()[
                        0] + tick_label_offset[0] * (colorbar.ax.get_xlim()[1] - colorbar.ax.get_xlim()[0]),
                    ticks[i] + tick_label_offset[1] *
                    (colorbar.ax.get_ylim()[1] - colorbar.ax.get_ylim()[0]),
                    text.float_to_latex(
                        min + (ticks[i] - min) / scale_factor, tick_label_format),
                    fontsize=font_size,
                    ha='center', va='center',
                    rotation=tick_label_angle, zorder=z_order)
            )
            # bottleneck - end


    # stop_time = time.time()
    # print(f"\t\tTime for colorbartick block 1 = {stop_time - start_time:.2f} s", flush=True)

    # start_time = time.time()
    '''
    if prune:
        # remove ticks and tick lables for ticks that overlap

        fig = colorbar.ax.figure
        # fig.canvas.draw()
        renderer = fig.canvas.get_renderer()  # Get the renderer

        # run through all ticks
        for i in range(len(tick_labels)):
            for j in range(i + 1, len(tick_labels)):

                tick_label_1 = tick_labels[i].get_window_extent(renderer)
                tick_label_2 = tick_labels[j].get_window_extent(renderer)

                if tick_label_1.overlaps(tick_label_2):
                    # if two ticks overlap, remove one of them

                    tick_labels[j].set_visible(False)
                    if j < len(tick_lines[j]):
                        tick_lines[j][0].remove()
'''
    
    # stop_time = time.time()
    # print(f"\t\tTime for colorbartick block 2 = {stop_time - start_time:.2f} s", flush=True)


# create a list of ticks on a 'base 10 ' grid between 'min' and 'max'
def ticks_base_10(min, max, n):
    # increment
    delta = 10 ** np.floor(np.log10(np.max([np.abs(max), np.abs(min)])))

    # set the list of ticks to a preliminary list containing only the lowest and highest values
    ticks = [ceil_base_10(min), cal.floor_base_10(max)]

    if np.abs(max) > np.abs(min):

        x = ceil_base_10(max)
        while x > min:
            if x < max:
                ticks.append(x)
            x -= delta

        ticks.sort()

    else:

        x = cal.floor_base_10(min)
        while x < max:
            if x > min:
                ticks.append(x)
            x += delta

        ticks.sort()

    result = lis.purge_list(ticks, n)

    return list(dict.fromkeys(result))


'''
plot axes for a two-dimensional plot
Input values:
    * Mandatory
        - 'ax': the axis where the axes will be plotted
        - 'origin': the origin of the numerical values of the axes(a vector with two components, [origin_x, origin_y])
        - 'length': the length of the numerical values of the lengths(spans) of the axes(a vector wit two components[length_x, length_y])

    * Optional:
        - 'tick_length': the length of the ticks on each axis, [tick_length_x, tick_length_y]
        - 'tick_n_bins' (const.default_tick_n_bins): maximal number of intervals for ticks
        - 'tick_prune' (const.default_tick_prune): whether to prune extremal ticks, it can be 'lower', 'upper', 'both' or `None`
        - 'tick_steps' (const.default_tick_steps): multiples according to which ticks will be 
        - 'line_width': the line width of the axes
        - 'axis_label_angle': the rotation angle of the labels of the axes, [axis_label_angle_x, axis_label_angle_y]
        - 'axis_label_offset': the offsets of the axis labels[axis_label_offset_x, axis_label_offset_y]
        - 'tick_label_offset': the offsets of the tick labels[tick_label_offset_x, tick_label_offset_y]
        - 'tick_label_format': the numerical format of tick labels, either 'e' or 'f' for each entry. It is a list of the form[tick_label_format_x, tick_label_format_y]
        - 'font_size': font size of the labels of the axes, [font_size_x, font_size_y]
        - 'z_order': the z order of the plot
        - 'axis_origin': the origin where the axes will be placed[axis_origin_x, axis_origin_y]
        - 'tick_label_angle': the rotation angle of the tick labels of each axis, [tick_label_angle_x, tick_label_angle_y]
        - 'axis_bounds': the bounds of the axes, [[x_min, x_max], [y_min, y_max]]
        - 'margin': margin(as a fraction of length) to be included in 'axis_bounds', [maring_x, margin_y]
        - 'axis_label': the labels of each axis, [label_x, label_y]
        - 'plot_label_offset': offset of the plot label[plot_label_offset_x, plot_label_offset_y]
        - 'plot_label_font_size' = font size of the plot label
        - 'plot_label': the label of the plot
        - 'minor_tick_length': the lengths of minor ticks
        - 'colorbar_axis', 'colorbar_axis_offset': the positions and offsets  of a colorbar relative to the axes plotted by this method. If 'colorbar_axis' is not None, the method will set the position of 'colorbar_axis' equal to the origin of the axes box width + 'colorbar_axis_offset', where 'colobar_axis_offset' is expressed in units of the[width, height] of the axes box width and height, respectively. If a single colorbar is provided, then `colorbar_axis` and `colorbar_axis_offset` are simple objects. If multiple colorbars are prvodied, then 
            `colorbar_axis = [colocbar_0_axis, colorbar_1_axis, ..., colorbar_[n_colorbar_axes-1] ]`
            `colorbar_axis_offest = [colorbar_0_axis_offset, colorbar_1_axis_offset, ..., colorbar_axis_offset__[n_colorbar_axes-1] ]`
        where each entry corresponds to a colorbar. 
        - `n_colorbar_axes`: number of colorbar axes to be plotted 
'''


def plot_2d_axes(ax, origin, length,
                 tick_length=[const.default_tick_length] * 2,
                 tick_n_bins=[const.default_tick_n_bins] * 2,
                 tick_prune=[const.default_tick_prune] * 2,
                 tick_steps=[const.default_tick_steps] * 2,
                 scale=[const.default_axis_scale] * 2,
                 log_base=[const.default_log_base] * 2,
                 line_width=[const.default_line_width] * 2,
                 axis_label=[None, None],
                 axis_label_angle=[0, 0],
                 axis_label_offset=[0, 0],
                 tick_label_offset=[0, 0],
                 tick_label_format=[const.default_label_format] * 2,
                 tick_label_n_digits = [const.default_n_digits] * 2, 
                 font_size=[const.default_font_size, const.default_font_size],
                 z_order=0,
                 axis_origin=[None] * 2,
                 tick_label_angle=[0, 0],
                 axis_bound=[None] * 2,
                 margin=[0, 0],
                 plot_label_offset=[0, 0],
                 plot_label_font_size=const.default_font_size,
                 plot_label=None,
                 n_minor_ticks=[None] * 2,
                 minor_tick_length=[const.default_minor_tick_length] * 2,
                 colorbar_axis=None,
                 colorbar_axis_offset=[0]*2,
                 n_colorbar_axes=const.default_n_colorbar_axes):

    dim = 2

    if axis_origin is ([None] * 2):

        axis_origin = [0] * dim

    # plot the axes
    for i in range(dim):

        # set the limits of the axis
        set_2d_axis_limits(ax, origin, length, i,
                           axis_origin=axis_origin,
                           axis_bound=axis_bound,
                           margin=margin)

        # plot the axis
        plot_2d_axis(
            ax, origin, length, i,
            scale=scale[i],
            log_base=log_base[i],
            tick_length=tick_length,
            tick_n_bins=tick_n_bins[i],
            tick_prune=tick_prune[i],
            tick_steps=tick_steps[i],
            line_width=line_width[i],
            axis_label=axis_label[i],
            axis_label_offset=axis_label_offset,
            axis_label_angle=axis_label_angle[i],
            tick_label_offset=tick_label_offset,
            tick_label_format=tick_label_format[i],
            tick_label_n_digits=tick_label_n_digits[i], 
            tick_label_angle=tick_label_angle[i],
            n_minor_ticks=n_minor_ticks[i],
            minor_tick_length=minor_tick_length,
            font_size=font_size[i],
            z_order=z_order,
            axis_origin=axis_origin
        )

    if plot_label != None:
        # draw the plot label

        if scale == (['lin'] * 2):

            ax.text(origin[0] + plot_label_offset[0] * length[0], origin[1] + plot_label_offset[1] * length[1],
                    rf'${plot_label}$',
                    fontsize=plot_label_font_size,
                    ha='center',
                    va='center',
                    zorder=z_order)

        elif scale == (['log'] * 2):

            pass

            ax.text(
                np.emath.logn(log_base[0], origin[0]) + np.emath.logn(
                    log_base[0], (origin[0] + length[0])/origin[0]) * plot_label_offset[0],
                np.emath.logn(log_base[1], origin[1]) + np.emath.logn(
                    log_base[1], (origin[1] + length[1])/origin[1]) * plot_label_offset[1],
                rf'${plot_label}$',
                fontsize=plot_label_font_size,
                ha='center',
                va='center',
                zorder=z_order)

        else:
            print('Error: scale does not allow to position axis label!')

    if colorbar_axis is not None:
        # `colorbar_axis` has been provided -> set its position(s) and size(s)
 
        # convert to lists `colorbar_axis` and `colorbar_axis_offset`
        if n_colorbar_axes == 1:
            
            colorbar_axes = [colorbar_axis]
            colorbar_axes_offset = [colorbar_axis_offset]

        else: 

            colorbar_axes = colorbar_axis
            colorbar_axes_offset = colorbar_axis_offset

        # Get axes position in figure coordinates
        ax_position_size = ax.get_position()

        for colorbar_axis_dummy, colorbar_axis_offset_dummy in zip(colorbar_axes, colorbar_axes_offset):
            # loop through the entries of `colorbar_axes` and `colorbar_axes_offset` and set the position and size of each corresponding colorbar

            # Get current colorbar size to preserve it
            colorbar_position_size = colorbar_axis_dummy.get_position()

            # Calculate position relative to axes bbox (not data coordinates)
            colorbar_position_dummy = [
                ax_position_size.x0 +
                colorbar_axis_offset_dummy[0] * ax_position_size.width,
                ax_position_size.y0 +
                colorbar_axis_offset_dummy[1] * ax_position_size.height
            ]

            colorbar_axis_dummy.set_position(
                [colorbar_position_dummy[0], colorbar_position_dummy[1], colorbar_position_size.width, colorbar_position_size.height])


# scale up by 'scale_factor' the scalar 'x' with respect to the reference value 'min'
def scale(x, min, scale_factor):
    return min + (x - min) * scale_factor


# scale up by 'scale_factors' the list 'v' with respect to the reference values 'mins'
def scale_list(v, mins, scale_factors):
    return [scale(v[i], mins[i], scale_factors[i]) for i in range(len(mins))]


'''
plot a curve with a color map on it
Input values
    * Mandatory:
        - 'ax': the axis where the plot will be made
        - 'X': the curve points
    * Optional:
        - 'color_map': the color map containing the colors
        - 'line_color' ' : the color with which the curve will be plotted if 'color_map' is None
        - 'line_width': the line with with which the color map will be plotted
        - 'plot_label': the plot label of the curve
        - 'alpha': the transparency
        - 'line_style' (const.default_line_style): the line style of the curve
        - 'z_order': the z order with which the curve will be drawn
        - 'legend': the text of the legend of the curve
'''


def plot_curve_grid(ax, X,
                    color_map=None,
                    line_color=const.default_color,
                    line_width=const.default_line_width,
                    legend='',
                    alpha=const.default_alpha,
                    clip_on=False,
                    line_style = const.default_line_style,
                    z_order=const.default_z_order):

    if color_map is None:

        ax.plot(X[:, 0], X[:, 1], 
                    color=line_color,
                    linewidth=line_width,
                    label=f'${legend}$',
                    alpha=alpha,
                    linestyle=line_style,
                    zorder=z_order,
                    clip_on=clip_on)[0]
    else:

        # Create line segments
        points = X.reshape(-1, 1, 2)
        segments = np.concatenate([points[:-1], points[1:]], axis=1)

        # Create line collection with colors
        lc = LineCollection(segments,
                            colors=color_map[:-1],
                            linewidth=line_width,
                            alpha=alpha,
                            zorder=z_order,
                            clip_on=clip_on)
        ax.add_collection(lc)
        ax.autoscale()


'''
plot a surface from the data in 'X', 'Y' and 'grid', with colormap 'color_map', with surface stride 'stride_surface' and opacity 'alpha_surface'
Plot  a grid on top of the surface with the same data, stride 'stride_grid' and line_width 'line_width_grid'
the surface and the surface grid are returned
'''


def plot_surface_grid(ax, X, Y, Z, color_map, surface_stride, grid_stride, surface_alpha, grid_line_width,
                      z_order=const.default_z_order):

    surface_grid = ax.plot_surface(X, Y, Z,
                                   edgecolor='black',
                                   rstride=grid_stride,
                                   cstride=grid_stride,
                                   alpha=0,
                                   linewidth=grid_line_width,
                                   shade=False,
                                   zorder=z_order
                                   )
    # RGBA with alpha=0 (fully transparent)
    surface_grid.set_facecolor((0, 0, 0, 0))

    if (len(color_map) != 0):
        surface = ax.plot_surface(X, Y, Z,
                                  facecolors=color_map,
                                  edgecolor='black',
                                  rstride=surface_stride,
                                  cstride=surface_stride,
                                  alpha=surface_alpha,
                                  linewidth=0,
                                  shade=False,
                                  zorder=z_order)
    else:
        surface = ax.plot_surface(X, Y, Z,
                                  color='gray',
                                  edgecolor='black',
                                  rstride=surface_stride,
                                  cstride=surface_stride,
                                  alpha=surface_alpha,
                                  linewidth=0,
                                  shade=False,
                                  zorder=z_order
                                  )

    return (surface, surface_grid)


'''
set the limits for a two- or three-dimensional axis
Input values: 
    - 'ax': the axis
    - 'mins', 'maxs': list of the min and max values of each axis. For example, mins = [min_x, min_y, min_z] for a three-dimensional axis
'''


def set_axes_limits(ax, mins, maxs):

    lengths = np.subtract(maxs, mins)

    if len(lengths) == 2:

        ax.set(
            xlim=[mins[0] - const.epsilon_axes * lengths[0],
                  maxs[0] + const.epsilon_axes * lengths[0]],
            ylim=[mins[1] - const.epsilon_axes * lengths[1],
                  maxs[1] + const.epsilon_axes * lengths[1]]
        )

    elif len(lengths) == 3:

        ax.set(
            xlim=[mins[0] - const.epsilon_axes * lengths[0],
                  maxs[0] + const.epsilon_axes * lengths[0]],
            ylim=[mins[1] - const.epsilon_axes * lengths[1],
                  maxs[1] + const.epsilon_axes * lengths[1]],
            zlim=[mins[2] - const.epsilon_axes * lengths[2],
                  maxs[2] + const.epsilon_axes * lengths[2]]
        )


'''
given the upper radius of the cone 'r', the intervals for the z axis 'z_min', 'z_max' and the z-value 'z_circle' where one wants to put the upper ring of the cone,
return the parameters for a cone: r_A_cone, r_B_cone, z_A_cone, z_B_cone,
'''


def set_cone(r, z_circle, z_min, z_max, scale_factor_z, height_fraction, omega_circle_const):
    # here z_A_cone > z_B_cone
    z_A_cone = scale(z_circle, z_min, scale_factor_z)
    r_A_cone = r

    # this sets the height of the cone
    z_B_cone = z_A_cone - (z_max - z_min) * scale_factor_z * height_fraction
    # the lower radius of the cone is set by the condition that the membrane is orthogonal to the cone at the membrane-cone junction
    r_B_cone = r_A_cone + (z_B_cone - z_A_cone) / omega_circle_const

    return r_A_cone, r_B_cone, z_A_cone, z_B_cone


'''
give the radius 'r' of the cylinder, the heights   'z_top' ('z_bottom') of the top(bottom) face, the min value for the z axis 'z_min' and the scale factor 'scale_factor' for the z axis,
return the cylinder parametrers z_A(z-value of the top face), z_B(z-value of the bottom face)
'''


def set_cylinder(r, z_top, z_bottom, z_min, scale_factor_z):
    # here z_A > z_B
    z_A = scale(z_top, z_min, scale_factor_z)
    z_B = scale(z_bottom, z_min, scale_factor_z)

    return z_A, z_B


# plot a line fom point 'r_start' to point 'r_end' by stretching it by the vector 'scale_factor' in each respective direction
def plot_line_scaled(ax, r_start, r_end, length, mins, scale_factors, line_width, color, alpha, z_order):

    r_start_scaled = scale_list(r_start, mins, scale_factors)
    r_end_scaled = scale_list(r_end, mins, scale_factors)

    dr_scaled = np.subtract(r_end_scaled, r_start_scaled)

    r_end_scaled = r_start_scaled + dr_scaled / \
        np.sqrt(np.dot(dr_scaled, dr_scaled)) * length

    r_start_end = list(zip(r_start_scaled, r_end_scaled))

    ax.plot(r_start_end[0], r_start_end[1], r_start_end[2],
            color=color, linewidth=line_width, alpha=alpha, zorder=z_order)


# rotation matrix about the y axis by an angle theta, theta > 0 corresponds to a rotation in counter-clock wise sense as seen from the tip of the arrow of the y axis
def R_y(theta):
    return [[np.cos(theta), 0, np.sin(theta)],
            [0, 1, 0],
            [-np.sin(theta), 0, np.cos(theta)]]


# rotation matrix about the z axis by an angle theta, theta > 0 corresponds to a rotation in counter-clock wise sense as seen from the tip of the arrow of the z axis
def R_z(theta):
    return [[np.cos(theta), -np.sin(theta), 0],
            [np.sin(theta), np.cos(theta), 0],
            [0, 0, 1]]


# rotation matrix about the z axis by an angle theta for 2d vectors, theta > 0 corresponds to a rotation in counter-clock wise sense as seen from the tip of the arrow of the z axis
def R_2d(theta):
    return [[np.cos(theta), -np.sin(theta)],
            [np.sin(theta), np.cos(theta)]]


# rotation corresponding to the polar angles theta, phi
def R(theta, phi):
    return np.matmul(R_z(phi), R_y(theta))


'''
remove axis 'axis'
Input values: 
    - `axis`: the axis to be removed
'''

def remove_axis(axis):
    axis.clear()
    axis.set_axis_off()
    axis.remove()  # This removes it from the figure entirely


'''
remove all axes in figure 'fig'
'''


def remove_all_axes(fig):
    axes = fig.get_axes()
    for axis in axes:
        remove_axis(axis)


'''
delete all axes of a figure: unlike 'remove_all_axes', this method uses 'delaxes' to remove the axes

Input values:
    - 'fig': the figure whose axes will be rewmoved
'''

def delete_all_axes(fig):
    for ax in fig.axes[:]:
        fig.delaxes(ax)


'''
interpolate a function of one variable in an interval

Input values:
    - 'data': the data of the function, where the function value is written in column "f" and the x values in column ":0"
    - 'n_bins': the number of bins in which the interpoplated x interval will be divided
    - 'x_min', 'x_max' [optional]: min and max values of the x interval where interpolation will be made. If either of these is set to 'None', x_min and x_max will be set to the min and max value in data[":0"]
    - 'interpolation_method' [optional]: the method used to make the interpolation
Return values:
    - 'values_grid': a zipped array[(x_0, f_0), (x_1, f_1), ...] of the interpolated values
    - 'points_grid'; the values of the x axis[x_0, x_1, ..]
'''

def interpolate_1d_function(data, n_bins, x_min=None, x_max=None, interpolation_method='cubic'):

    if x_min is None:
        x_min = min(data[":0"])

    if x_max is None:
        x_max = max(data[":0"])

    points_grid = np.linspace(x_min, x_max, n_bins)

    points = data[":0"].values
    values = data["f"].values

    F = interp1d(points, values, kind=interpolation_method)

    values_grid = np.array(list(zip(points_grid, F(points_grid))))

    return values_grid, points_grid


'''
interpolate a set of discrete data for a surface f(x, y) into a grid of points. If the original data does not cover a region of the grid of points, extrapolation is used.

- Input values:
    * Mandatory:
        - 'data': the data containing the values of x, y and f(x, y)
        - 'mins', 'maxs' the bounds of the region where the interpolation should be made
        - 'n_bins' the number of bins(for x and y, in each entry) in which the intervals given by 'mins' and 'maxs' should be divided
    * Optional:
        - 'scale_factor': the scale factor for the field f
        - 'label_x_column' ... the labels for x, y, and f in 'data'
        - 'method': the interpolation method. If it is equal to 'rbf', the RBFInterpolator(which extrapolates in regions where the original data is not defined) is used. If 'griddata', the griddata method is used.
        - 'griddata_method' ('cubic'): the interpolation method to be used if 'griddata' is chosen 
        - 'f_min': the minimal value of the field with recspect to which the rescaling with 'scale_factor' will be made, if f_min != None
        - 'margin': if set, this margin reduces the rectangle defined by 'mins' 'maxs' on all its sides, in order to avoid issues with data values at the boundary of the rectangle
'''


def interpolate_surface(data, mins, maxs, n_bins,
                        scale_factor=const.default_scale_factor,
                        f_min=None,
                        method='rbf',
                        griddata_method='cubic',
                        label_x_column=':0', label_y_column=':1', label_f_column='f',
                        margin=0):
    
    # remove duplicates from data which have the same values of :0, :1 and :2. This is needed for DG fields, for which 'data' has duplicate corresponding to the same DOF shared by different cells

    data_no_duplicates = data.drop_duplicates(subset=[":0", ":1"])

    X, Y = np.meshgrid(np.linspace(mins[0] + margin, maxs[0] - margin, n_bins[0]), np.linspace(mins[1] + margin, maxs[1] - margin, n_bins[1]),
                       indexing='ij')

    # 1. re-arrange the x, y values into a points
    points = []
    points.extend([list(element) for element in zip(data_no_duplicates[label_x_column], data_no_duplicates[label_y_column])])

    # 2 re-arrange the function  values into values
    if f_min != None:

        values = data_no_duplicates[label_f_column].apply(lambda x: scale(x, f_min, scale_factor))

    else:

        values = data_no_duplicates[label_f_column]

    # 3 interpolate values and points, and write the result of the interpolated function on the lattice (X, Y) into grid
    if method == 'rbf':

        rbf = RBFInterpolator(points, values, kernel='thin_plate_spline')
        Z = rbf(np.column_stack([X.ravel(), Y.ravel()])).reshape(X.shape)

    elif method == 'griddata':

        Z = griddata(points, values, (X, Y), method=griddata_method)

    norm_Z_min, norm_Z_max, norm_Z = cal.min_max_scalar_field(Z)

    return X, Y, Z, norm_Z_min, norm_Z_max, norm_Z


'''
given a set of discrete data for a curve in a two-dimensional plane, interpolate it into a grid of  points
Input values:
    - 'data'  < class 'pandas.core.frame.DataFrame' >: the array containing the values of the curve
    - 'x_min', 'x_max' < class 'float' >: the bounds of the interval for the parameter t by which the curve is parameterized
    - 'n_bins' < class 'int' >: the number of bins in which the interval [x_min, x_max] is divided

Return values:
    - 'values_grid' < class 'numpy.ndarray' >: the array containing the values of the curve interpolated on the grid of n_bins points, [X_1, X_2]
    - 'points_grid': array of values of the parameter t by which the curve is parameterized, on which `values_grid` are computed
'''


def interpolate_curve(data, x_min, x_max, n_bins):

    points_grid = np.linspace(x_min, x_max, n_bins)

    points = data[":0"].values
    values_X1 = data["f:0"].values
    values_X2 = data["f:1"].values

    X1 = interp1d(points, values_X1, kind='cubic', fill_value='extrapolate')
    X2 = interp1d(points, values_X2, kind='cubic', fill_value='extrapolate')

    values_grid = np.array(list(zip(X1(points_grid), X2(points_grid))))

    return values_grid, points_grid


'''
plot a line
Input values: 
    - 'ax' the axis where to plot the line
    - 'p_start', 'p_end' the start and end points of the line
    - 'color' the color of the line
    - 'line_width' the linewidth  of the line
    - 'z_order' the z_order of the line
'''

def plot_line(ax, p_start, p_end, color, line_width, z_order):
    X, Y = tabulate_line(p_start, p_end)
    line = ax.plot(X, Y, color=color, zorder=z_order, linewidth=line_width)

    return line


'''
set the limits for 2d axes
Input values:
    * Mandatory:
        - 'ax': the Matplotlib axis whose limits should be set
        - 'origin': lower-left physical origin of the domain(x0, y0)
        - 'length': physical size of the domain in x and y directions(Lx, Ly)
    * Optional
        - 'axis_origin':  (x, y) origin of the drawn axes, in units of
                        the domain length(e.g. [0, 0] puts axes at bottom-left).
                        Used only when 'axis_bounds' is not provided.
        - 'axis_bounds': optional explicit axis bounds
                        ([[xmin, xmax], [ymin, ymax]]). When provided, these
                        override all other heuristics.
        - 'margin': extra fractional margin added around the domain in the
                        x and y directions(e.g. [0.05, 0.05] adds 5 % padding)
'''


def set_2d_axis_limits(ax, origin, length, direction_id,
                       axis_origin=[None] * 2,
                       axis_bound=[None] * 2,
                       margin=[0] * 2
                       ):

    if axis_bound == ([None] * 2):
        # axis_bounds has not been specified -> set the axis bounds accoding to axis_origin, origin and length, in such a way that the axes will be visible

        if axis_origin == ([None] * 2):
            # axis_origin has not been specified -> set it to [0]*2
            axis_origin = [0] * 2

        if direction_id == 0:

            set_axis_limit(
                ax,
                [
                    min(
                        origin[0],
                        origin[0] + length[0] * axis_origin[1]
                    ),
                    max(
                        origin[0] + length[0] * (1 + margin[0]),
                        origin[0] + length[0] * axis_origin[1]
                    )
                ],
                direction_id
            )

        elif direction_id == 1:

            set_axis_limit(
                ax,
                [
                    min(
                        origin[1],
                        origin[1] + length[1] * axis_origin[0],
                    ),
                    max(
                        origin[1] + length[1]*(1 + margin[1]),
                        origin[1] + length[1] * axis_origin[0]
                    )
                ],
                direction_id
            )

    else:
        # axis_bounds have been specified -> set the axis bounds according to them

        if direction_id == 0:

            set_axis_limit(
                ax,
                [axis_bound[0][0] - length[0] * margin[0],
                 axis_bound[0][1] + length[0] * margin[0]],
                direction_id
            )

        elif direction_id == 1:

            set_axis_limit(
                ax,
                [axis_bound[1][0] - length[1] * margin[1],
                 axis_bound[1][1] + length[1] * margin[1]],
                direction_id
            )


'''
Set axis limits for a 2D plot with margins in logarithmic space. Margins are applied proportionally to the logarithmic span of each axis.
For example, a margin of 0.1 adds 10% of the log-space range on each side.

Input values:
    * Mandatory:
        - ax : matplotlib.axes.Axes
            The axes object to modify.
        - min_max : list of lists: Minimum and maximum values for each axis: [[x_min, x_max], [y_min, y_max]].
    * Optional
        -  margin : list of lists, margin fractions in log space for each axis: [[x_left, x_right], [y_bottom, y_top]].
        -  log_base : float, base for logarithmic calculations.
'''


def set_2d_axis_limits_margin(ax, min_max,
                              margin=[[0] * 2]*2,
                              log_base=const.default_log_base):

    ax.set_xlim(
        np.emath.logn(log_base, min_max[0][0]) - margin[0][0] * (
            np.emath.logn(log_base, min_max[0][1]/min_max[0][0])),
        np.emath.logn(log_base, min_max[0][1]) + margin[0][1] * (
            np.emath.logn(log_base, min_max[0][1]/min_max[0][0]))
    )
    ax.set_ylim(
        np.emath.logn(log_base, min_max[1][0]) - margin[1][0] * (
            np.emath.logn(log_base, min_max[1][1]/min_max[1][0])),
        np.emath.logn(log_base, min_max[1][1]) + margin[1][1] * (
            np.emath.logn(log_base, min_max[1][1]/min_max[1][0]))
    )


'''
set the limits of a set of axes(2d or 3d)
Input values:
    - 'ax': the set of axes
    - 'min_max': [min, max], the min and max values to be set
    - 'direction_id': the direction of the axis in the set of axes for which the direction will be set
'''


def set_axis_limit(ax, min_max, direction_id):

    if direction_id == 0:
        ax.set_xlim(min_max)
    elif direction_id == 1:
        ax.set_ylim(min_max)
    elif direction_id == 2:
        ax.set_ylim(min_max)


'''
plot a circle:
- 'ax' the axis where to plot the circle
- 'r' the radius of the circle
- 'c_r': the center of the circle
- 'line_width': the line width of the circle
- 'z_order' the z_order of the circle
'''


def plot_circle(ax, r, cr, color, line_width, z_order):
    X, Y = tabulate_cicle(r, cr)
    circle = ax.plot(X, Y, color=color, zorder=z_order, linewidth=line_width)

    return circle


'''
plot a rectangle

Input values: 
    - 'ax' the axis where to plot the rectangle
    - 'p_left_bottom' the left bottom point of the rectangle
    - 'L', 'h': width and height of the rectangle
    - 'color': the color of the rectangle
    - 'line_width': the line width of the rectangle
    - 'z_order' the z_order of the rectangle

Return values:
    - 'rectangle': a list of the rectangle segments
'''


def plot_rectangle(ax, p_left_bottom, L, h, color, line_width, z_order):
    rectangle = []

    rectangle.append(plot_line(ax, p_left_bottom, np.add(
        p_left_bottom, [L, 0, 0]), color, line_width, z_order))
    rectangle.append(
        plot_line(ax, np.add(p_left_bottom, [L, 0, 0]), np.add(p_left_bottom, [L, h, 0]), color, line_width, z_order))
    rectangle.append(
        plot_line(ax, np.add(p_left_bottom, [L, h, 0]), np.add(p_left_bottom, [0, h, 0]), color, line_width, z_order))
    rectangle.append(
        plot_line(ax, np.add(p_left_bottom, [0, h, 0]), np.add(p_left_bottom, p_left_bottom), color, line_width,
                  z_order))

    return rectangle


'''
plot a mesh by drawing its edges
Input values
    * Mandatory: 
        - 'ax': the axis where the mesh will be plotted
        - 'data_line_vertices': the data containing the coordinates of the lines which connect the vertices, as generated, for example, from
        'data_line_vertices = pd.read_csv(mesh_path + "line_vertices.csv", usecols=columns_line_vertices)'
        - 'line_width': the width of the mesh edges lines
        - 'color': the color of the mesh edges lines
        - 'alpha': the opacity with which the lines will be plotted
    * Optional:
        - 'zorder' (const.default_z_order): the z order
'''


def plot_mesh(ax, data_line_vertices, line_width, color, alpha, 
              zorder=const.default_z_order):

    points_start = []
    points_end = []
    points_start.extend([list(a) for a in
                         zip(data_line_vertices[clab.label_start_x_column], data_line_vertices[clab.label_start_y_column],
                             data_line_vertices[clab.label_start_z_column])])
    points_end.extend(
        [list(a) for a in zip(data_line_vertices[clab.label_end_x_column], data_line_vertices[clab.label_end_y_column],
                              data_line_vertices[clab.label_end_z_column])])

    for i in range(len(points_start)):
        ax.plot([points_start[i][0], points_end[i][0]], [points_start[i][1], points_end[i][1]],
                [points_start[i][2], points_end[i][2]], linewidth=line_width, color=color, alpha=alpha, zorder=zorder)

'''
plot the edges of a two-dimensional mesh
- Input values: 
    * Mandatory:
        - 'ax': the axis where the plot will be made
        - 'data_line_vertices': a dictionary containing the coordinates of the start and end vertices of each mesh edge, of the format
            data line vertices =        start:0   start:1  start:2     end:0     end:1  end:2
                                        0     p_start_0_x  p_start_0_y      0.0  p_end_0_x  p_end_0_y    0.0
                                        1     p_start_1_x  p_start_1_y      0.0  p_end_1_x  p_end_1_y    0.0
                                        ...
    * Optional: 
        - 'color': the color with wihch the edge lines will be plotted
        - 'alpha': the transparency with wihch the edge lines will be plotted
        - 'zorder': the z-order with wihch the edge lines will be plotted
        - 'clip_on': whether the plot should be clipped if it falls ouside the axis area
        - 'column_labels': [[label of x component of p start, ..., label of z component of p start], [label of x component of p end, ..., label of z component of p end]]

'''
def plot_2d_mesh(ax, data_line_vertices,
                 line_width=const.default_line_width,
                 color=const.default_color,
                 alpha=const.default_alpha,
                 zorder=const.default_z_order,
                 clip_on=False,
                 column_labels=[[clab.label_start_x_column, clab.label_start_y_column, clab.label_start_z_column], [clab.label_end_x_column, clab.label_end_y_column, clab.label_end_z_column]]
                ):


    '''
    start_vertices contains a list of vertices of start points of each edge:
    start_vertices = [[p_start_0_x, p_start_0_y],
                        [p_start_1_x, p_start_1_y],...
                        ] 
    len(start_vertices) = [number of edges in the mesh]
    '''
    start_vertices =         np.column_stack([
            data_line_vertices[column_labels[0][0]],
            data_line_vertices[column_labels[0][1]]
        ])
    
    '''
    end_vertices contains a list of vertices of end points of each edge:
    end_vertices = [[p_end_0_x, p_end_0_y],
                        [p_end_1_x, p_end_1_y],...
                        ] 
    len(end_vertices) = [number of edges in the mesh]
    '''
    end_vertices =         np.column_stack([
            data_line_vertices[column_labels[1][0]],
            data_line_vertices[column_labels[1][1]]
        ])

    '''
    start_end_segments is a list of length = [number of edges in the mesh] and is of the form
     start_end_segments = 
    [
        [[p_start_0_x, p_start_0_y], [p_end_0_x, p_end_0_y]],
        [[[p_start_1_x, p_start_1_y], [p_end_1_x, p_end_1_y]],
        ...                
    ] 
    '''
    start_end_segments = np.stack([
        start_vertices,
        end_vertices
    ], axis=1)  # shape: (n_edges, 2, 2)

    lc = LineCollection(start_end_segments,
                        linewidths=line_width,
                        colors=color,
                        alpha=alpha,
                        zorder=zorder,
                        clip_on=clip_on)
    ax.add_collection(lc)



'''
azimuth and altitude of the plot as a function of the step of the animation, which depend on the animation step in order to make the viewpoint move nicely

Input values: 
    - `n`: the index of the snapshot of the animaiton, n = 0, ..., N-1
    - `N`: the total number of snapshots of the animation
    - `altitude_min_max`: [minimal altitude, maximal altitude]
    - `azimuth_min_max`: [minimal azimuth, maximal azimuth]

Return values:
    - [azimuth(n), altitude(n)]
'''
def azimuth_altitude(n, N, azimuth_min_max, altitude_min_max):

    return azimuth_min_max[0] + (azimuth_min_max[1] - azimuth_min_max[0]) * n / N, altitude_min_max[0] + (altitude_min_max[1] - altitude_min_max[0]) * (1 - np.cos(2 * np.pi * n / N)) / 2



'''
draw a masking area in an given by a rectangle on bottom and a curve as top edge of the rectangle
Input values: 
    * Mandatory: 
        - `ax`: the axis where the masking area will be drawn
        - `axis_min_max`: [[x_min, x_max], [y_min, y_max]] boundaries of the axis
        - `data_u_mesh`: pandas dataframe for the displacement field `u` of the mesh
        - `data_ref_boundary_vertices_mesh_1`: pandas dataframe containing the coordinates of the vertices of the curve on the top edge in the reference configuration
        - `parameters`: pandas dataframe for the figure parameters
        - `mesh_parameters`: pandas dataframe for the mesh parameters
    * Optional: 
        - `margin` ([0]*2): margin to be used for the mask
        - `zorder` (const.high_z_order): z order of the mask

Return values: 
'''
def draw_masking_area(ax, axis_min_max, data_u_msh, data_ref_boundary_vertices_mesh_1, parameters, mesh_parameters,
                    margin=[0]*2,
                    zorder=const.high_z_order):

    # 1. interpolate the mesh displacement field and construct the sequence of segments of the line corresponding to sub_mesh_1 by adding to the line in the reference configuration the displacement field

    U_interp_x = NearestNDInterpolator(data_u_msh[[':0', ':1']].values, data_u_msh['f:0'].values)
    U_interp_y = NearestNDInterpolator(data_u_msh[[':0', ':1']].values, data_u_msh['f:1'].values)

    h_step = np.max(data_u_msh[':1'])

    data_def_boundary_vertices_mesh_1 = []
    for _, row in data_ref_boundary_vertices_mesh_1.iterrows():
        data_def_boundary_vertices_mesh_1.append(
            np.add(
                [row[':0'], row[':1']],
                [U_interp_x(row[':0'], row[':1']),
                 U_interp_y(row[':0'], row[':1'])]
            )
        )


    # 2.  add to the sequence of lines above the top-left and top-right and bottom-right extremal points of the region to cover
    # 2.1 two points at the bottom-right corner
    data_def_boundary_vertices_mesh_1.insert(0, (
        mesh_parameters['L'] + U_interp_x(mesh_parameters['L'], h_step),
        h_step + U_interp_y(mesh_parameters['L'], h_step)
    )
    )
    data_def_boundary_vertices_mesh_1.insert(0, (
        mesh_parameters['L'] + U_interp_x(mesh_parameters['L'], h_step) +
        margin[0] * (axis_min_max[0][1] - axis_min_max[0][0]),
        h_step + U_interp_y(mesh_parameters['L'], h_step)
    )
    )

    # 2.2 two points at bottom-left corner
    data_def_boundary_vertices_mesh_1.append(
        [data_def_boundary_vertices_mesh_1[-1][0], 0]
    )

    data_def_boundary_vertices_mesh_1.append(
        [data_def_boundary_vertices_mesh_1[-1][0] - (margin[0] * (axis_min_max[0]
                      [1] - axis_min_max[0][0])), 0]
    )

    # 2.3 top-left point
    data_def_boundary_vertices_mesh_1.append((
        data_def_boundary_vertices_mesh_1[-1][0],
        axis_min_max[1][1] + margin[1] *
        (axis_min_max[1][1] - axis_min_max[1][0])
    ))
    # 2.4 top-right point
    data_def_boundary_vertices_mesh_1.append((
        mesh_parameters['L'] + U_interp_x(mesh_parameters['L'], h_step) +  margin[0] * (axis_min_max[0][1] - axis_min_max[0][0]),
        axis_min_max[1][1] + margin[1] *
        (axis_min_max[1][1] - axis_min_max[1][0])
    ))



    # 3. plot the  polygon in order to hide the arrows
    poly = Polygon(data_def_boundary_vertices_mesh_1, fill=True,
                   linewidth=parameters['plot_line_width'], 
                   edgecolor='white', 
                   facecolor='white', 
                   clip_on=False,
                   zorder=zorder)
    ax.add_patch(poly)

    return data_def_boundary_vertices_mesh_1
    
'''
draw a contour plof of a funciton of three variables in a box
Input values: 
    * Mandatory:
        - `f`: the function
        - `f_0`: the contour value. The surfaces corresponding to `f = f_0` will be drawn. 
        - `r`: [r_x, r_y, r_z]: origin of the box
        - `L`: [L_x, L_y, L_z]: length of the box
        - `n_bins`: [n_bins_x, n_bins_y, n_bins_z] number of bin in which the three-dimensional box will be divided
        - `ax`: the axis where the contour will be divided
    * Optional: 
        - 'alpha`: transparency
        - `edgecolor`: color of the edges of the contour surface
        - `facecolor`: color of the faces of the contour surface
        - `line_width`: line width of the lines of the edges
Return values: 
    - `x`, `y`, `z`: `[x_0, x_1, ...], [y_0, y_1, ...], [z_0, z_1, ...]` grid of ponints used to build the contour surface
'''
def contour_plot(f, f_0, r, L, n_bins, ax, 
                alpha=const.default_alpha, 
                edgecolor=const.default_color, 
                facecolor=const.default_face_color,
                line_width=const.default_line_width):

    # 1. sample f(x, y, z) on a regular grid

    # 1.1 create a regular grid
    x = np.linspace(r[0], r[0]+L[0], n_bins[0])
    y = np.linspace(r[1], r[1]+L[1], n_bins[1])
    z = np.linspace(r[2], r[2]+L[2], n_bins[2])

    # 1.2 define grid spacing
    dx = x[1] - x[0]
    dy = y[1] - y[0]
    dz = z[1] - z[0]


    X, Y, Z = np.meshgrid(x, y, z, indexing="ij")   # 'ij' so axes match (x, y, z)

    '''
    `F` are the values of the function on the grid `X`, `Y`, `Z`
    F = [
    [
        [F_000, F_001, ...],
        [F_010, F_011, ...],
        ...
    ],
    [
        [F_100, F_101, ...],
        [F_110, F_111, ...],
        ...
    ],
    ...
    ]

    '''
    F = f(X, Y, Z)    

                               

    '''
    Extract the isosurface (vertices are returned in index units → rescale with spacing)
    `vertices` are the coordinates of the vertices of the triangiulation 
    vertices = [
        [v_0_x, v_0_y, v_0_z],
        [v_1_x, v_1_y, v_1_z],
        ...
    ]

    faces is an array in which each entry correspond to one mesh facet: each entry of `faces` contains the collection of the indices in `vertices` of the vertices of the facet
    faces = [
        [id_0_0, id_0_1, id_0_2],
        [id_1_0, id_1_1, id_1_2],
        ...
    ] 
    '''

    vertices, faces, _, _ = marching_cubes(
        F, level=f_0,
        spacing=(dx, dy, dz)
    )
    # marching_cubes assumes that vertices are centered at [x[0], y[0], z[0] -> shift to physical coordinates
    vertices += np.array([x[0], y[0], z[0]])           

    # ax.plot_trisurf(verts[:, 0], verts[:, 1], faces, verts[:, 2],
                    # cmap="viridis", linewidth=1, alpha=1, antialiased=True)
    ax.add_collection3d(Poly3DCollection(vertices[faces], 
                                         alpha=alpha, 
                                         edgecolor=edgecolor, 
                                         facecolor=facecolor,
                                         lw=line_width)
                        )

    return [x, y, z]


'''
return a dataframe containing the edges of a set of tetrahedra
Input values: 
    - `data_tetrahedra`: a pandas dataframe containing the IDs as written in `data_vertices` of the vertices constituting each tetrahedron

        data_tetrahedra = 
        'p_1',...,'p_3'
        
        id_vertex_1_of_tetrahderon_0, ..., id_vertex_4_of_tetrahderon_0,
        id_vertex_1_of_tetrahderon_1, ..., id_vertex_4_of_tetrahderon_1,
        ...

    - `data_vertices`: vertex coordinates

        data_vertices =

        ':0',':1',':2'
        p_0_x,p_0_y,p_0_z,
        p_1_x,p_1_y,p_1_z,
        ...
    
Return values: 

    - clab.label_start_x_column,clab.label_start_y_column,clab.label_start_z_column,clab.label_end_x_column,clab.label_end_y_column,clab.label_end_z_column
    p_0_start_x,...,p_0_start_z,p_0_end_x,...,p_0_end_z
    p_1_start_x,...,p_1_start_z,p_1_end_x,...,p_1_end_z
    ...
'''
def tetrahedra_data_frame(data_tetrahedra, data_vertices):

    '''
    build a list of vertex coordinates of tetrahedra
    tetrahedra_vertex_coordinates = 
    [
        [
        [v_0_0_x, v_0_0_y, v_0_0_z],
        ...,
        [v_0_3_x, v_0_3_y, v_0_3_z],
        ],

        [
        [v_1_0_x, v_1_0_y, v_1_0_z],
        ...,
        [v_1_3_x, v_1_3_y, v_1_3_z],
        ],

        ...
    
    ]
    '''
    tetrahedra_vertex_coordinates = []
    for i in range(len(data_tetrahedra)):
        
        p_1_tag = data_tetrahedra['p_1'][i]
        p_2_tag = data_tetrahedra['p_2'][i]
        p_3_tag = data_tetrahedra['p_3'][i]
        p_4_tag = data_tetrahedra['p_4'][i]

        tetrahedra_vertex_coordinates.append([
            [data_vertices[':0'][p_1_tag], data_vertices[':1'][p_1_tag], data_vertices[':2'][p_1_tag]], 
            [data_vertices[':0'][p_2_tag], data_vertices[':1'][p_2_tag], data_vertices[':2'][p_2_tag]],
            [data_vertices[':0'][p_3_tag], data_vertices[':1'][p_3_tag], data_vertices[':2'][p_3_tag]],
            [data_vertices[':0'][p_4_tag], data_vertices[':1'][p_4_tag], data_vertices[':2'][p_4_tag]]
            ])

    tetrahedra_vertex_coordinates = np.array(tetrahedra_vertex_coordinates)

    start = []
    end = []
    for tetrahedron in tetrahedra_vertex_coordinates:      
        for a, b in const.tetrahedron_edge_pairs:
            start.append(tetrahedron[a])
            end.append(tetrahedron[b])

    start = np.array(start)                 
    end   = np.array(end)

    tetrahedra_edge_data_frame = pd.DataFrame({
            clab.label_start_x_column: start[:, 0],
            clab.label_start_y_column: start[:, 1],
            clab.label_start_z_column: start[:, 2],
            clab.label_end_x_column:   end[:, 0],
            clab.label_end_y_column:   end[:, 1],
            clab.label_end_z_column:   end[:, 2],
        })

    return tetrahedra_edge_data_frame
