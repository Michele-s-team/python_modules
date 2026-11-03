from matplotlib.ticker import MaxNLocator
from mpl_toolkits.mplot3d import proj3d
import numpy as np

import calculus.utils as cal
import constants.utils as const
import graphics.utils as gr
import list.utils as lis


'''
generate the ticks for a plot on an axis between a minimum and a maximum value
Input values: 
    * Mandatory: 
        - 'min', 'max': the minimal and maximal values on the axis
        - 'custom_ticks' [optional]: a set of custom ticks to add to the list of generated ticks
        - 'scale' [optional]: the scale of the axis for which ticks will be generated, 'lin' or 'log'
        - 'log_base' [optional]: for 'scale' = 'log', the base of the logarithmic ticks
    * Optional:
        - `scale` (`const.default_tick_scale`): the scale of the ticks. If "lin" ("log"), ticks will be generated in linear (log) scale
        - `log_base` (`const.default_log_base`): the base of the log for log-scale ticks 
        - `n_bins`: maximal number of intervals between ticks. 
        - `prune` ("both"): whether to prune smallest and largest generated tick, it can be 'lower', 'upper', 'both' or `None`
        - `steps` (const.default_tick_steps): multiples according to which ticks will be generated. For example, if `steps= [1,5]` ticks will be placed at multiples of `1` an `5`

Return values:
    - a list of tick values. The method is such that at least two ticks are generated
'''


def generate_ticks(min, max, 
                   scale=const.default_tick_scale, 
                   log_base=const.default_log_base,
                   n_bins=const.default_tick_n_bins,
                   prune=const.default_tick_prune,
                   steps=const.default_tick_steps):

    if scale == 'lin':

        tick_min = min
        tick_max = max
      
    elif scale == 'log':

        tick_min = np.emath.logn(log_base, min)
        tick_max = np.emath.logn(log_base, max)

    ticks = MaxNLocator(
                    nbins=n_bins, 
                    steps=steps,
                    prune=prune).tick_values(tick_min, tick_max)

    # keep only the ticks inside [tick_min, tick_max]: the others are not shown,
    # and if kept they can make the purge below leave a single visible tick
    eps = const.default_small_threshold * abs(tick_max - tick_min)
    ticks = ticks[(ticks >= tick_min - eps) & (ticks <= tick_max + eps)]

    if len(ticks) > n_bins - 1:
        # `MaxNLocator` generated more than `n_bins+1` ticks -> remove some

        stride = int(np.ceil(len(ticks) / n_bins))
        # anchor at 0 if present, so the kept ticks stay "nice"
        if np.any(np.isclose(ticks, 0)):
            # an entry of `ticks` is clsoe to `0` 

            # find the position of the `0` tick in `ticks`
            zero_tick_position = int(np.argmin(np.abs(ticks)))

            # set `start` in such a way thtat the purged `ticks` contains the zero tick
            start = zero_tick_position % stride  

        else :
            # no entry in ticks is close to `0` -> set `start` to `0`
            start = 0

        # purge the ticks : take `ticks` starting from the entry `start` with stride `stride`
        purged_ticks = ticks[start::stride]

        while (len(purged_ticks) < 2) and (stride > 1):
            # decrease `stride` until at least two ticks are left

            stride -= 1
            start = start % stride
            purged_ticks = ticks[start::stride]

        ticks = purged_ticks

    return ticks


'''
plot a tick on a two-dimensional axis
Input values: 
    - 'ax': the matplotlib axis
    - 'axis_direction': 'x' or 'y', the direction of the axis
    - 'value': the numerical value of the tick
    - 'label': the tick label
    - 'tick_length': a list with two entries, one for 'x' and one for 'y'. The length of the tick relative to the max-min span of the relative axis. 
    - 'tick_label_offset':  a list with two entries, one for 'x' and one for 'y'. The offset of the tick with respect to the axis, relative to the max-min span of the relative axis. 
    - 'tick_label_format': 'f' or 'e', the numerical format of the tick
    - 'origin': a list with two entries, one for 'x' and one for 'y', the starting position of the axis
    - 'length': a list with two entries, one for 'x' and one for 'y', the length of the axis
    - 'axis_origin': the origin of the axis; for an 'y' axis, by varying axis_origin[0]  one shifts the y axis in the left-right direction of the plot, and similarly for axis_origin[1]
    - 'log_base' [optional]: the base of the logarithm for log-scale axes
    - 'font_size' [optional]: the font size
    - 'z_order' [optional] : the z order
    - 'color' [optional]: the tick color
    - 'line_width' [optional]: the line width of ticks
    - 'scale' [optional]: the scale of the axis, either 'lin' or 'log'
    - 'tick_label_angle' [optional]: the rotation angle with which the tick labels will be drawn
'''


def plot_2d_tick(ax, axis_direction_id, value, label, tick_length, tick_label_offset, tick_label_format, origin, length,
                 axis_origin=None,
                 log_base=const.default_log_base,
                 font_size=const.default_font_size,
                 z_order=const.default_z_order,
                 color=const.default_color,
                 line_width=const.default_line_width,
                 scale='lin',
                 tick_label_angle=const.default_tick_label_angle,
                 clip_on=False):

    dim = 2

    if axis_origin is None:
        axis_origin = origin

    if scale == 'lin':

        if axis_direction_id == 0:

            ax.plot(
                [value] * dim,
                [
                    origin[1] + length[1] * axis_origin[0],
                    origin[1] + length[1] * axis_origin[0] +
                    tick_length[0] * length[1]
                ],
                color=color, linewidth=line_width, zorder=z_order, clip_on=clip_on)

            if label != None:
                ax.text(value,
                        (origin[1] + length[1] * axis_origin[0]) -
                        tick_label_offset[0] * length[1],
                        label, fontsize=font_size, ha='center', va='center', zorder=z_order, rotation=tick_label_angle)

        elif axis_direction_id == 1:

            ax.plot([
                origin[0] + length[0] * axis_origin[1],
                origin[0] + length[0] * axis_origin[1] +
                    tick_length[1] * length[0]
                    ],
                    [value] * dim,
                    color=color, linewidth=line_width,
                    zorder=z_order, clip_on=clip_on)

            if label != None:
                ax.text(
                    (origin[0] + length[0] * axis_origin[1]) -
                    tick_label_offset[1] * length[0],
                    value,
                    label, fontsize=font_size, ha='center', va='center', zorder=z_order, rotation=tick_label_angle)

    elif scale == 'log':

        if axis_direction_id == 0:

            a = np.emath.logn(
                log_base, abs(origin[1] + length[1] * axis_origin[0]))

            ax.plot([value] * 2,
                    [np.emath.logn(
                        log_base, abs(origin[1] + length[1] * axis_origin[0])),
                     np.emath.logn(
                        log_base, abs(origin[1] + length[1] * axis_origin[0])) + tick_length[axis_direction_id] * np.emath.logn(log_base, (origin[1] + length[1])/origin[1])],
                    color=color,
                    linewidth=line_width,
                    zorder=z_order
                    )

            ax.text(value,
                    np.emath.logn(
                        log_base, abs(origin[1] + length[1] * axis_origin[0])) - np.emath.logn(log_base, (origin[1]+length[1])/origin[1]) * tick_label_offset[1],
                    label,
                    fontsize=font_size,
                    ha='center',
                    va='center',
                    zorder=z_order)

        elif axis_direction_id == 1:

            ax.plot(
                [np.emath.logn(
                    log_base, abs(origin[0] + length[0] * axis_origin[1])),
                 np.emath.logn(
                    log_base, abs(origin[0] + length[0] * axis_origin[1])) + tick_length[axis_direction_id] * np.emath.logn(log_base, (origin[0] + length[0])/origin[0])],
                [value] * 2,
                color=color,
                linewidth=line_width,
                zorder=z_order
            )

            ax.text(np.emath.logn(
                    log_base, abs(origin[0] + length[0] * axis_origin[1])) - np.emath.logn(log_base, (origin[0]+length[0])/origin[0]) * tick_label_offset[0], value,
                    label,
                    fontsize=font_size,
                    ha='center',
                    va='center',
                    zorder=z_order
                    )


'''
draw a text in a three-dimensional axis, by converting its 3d coordinates to 2d coordinates on the plane of the screen. This overcomes issues with plotting 3d text directly in matplotlib

Input values: 
    * Mandatory:
        - 'ax': the 3d axis where the text will be drawn
        - 'label': the text to be drawn
        - 'position_3d': the 3d coordinates of the text [x, y, z] with respect to the 3d axis
    * Optional:
        - 'font_size': the font size of the text
        - 'z_order': the z order of the text
        - 'tick_label_angle': the rotation angle of the text
'''


def draw_3d_text(ax, label, position_3d,
                 font_size=const.default_font_size,
                 z_order=const.default_z_order,
                 tick_label_angle=const.default_tick_label_angle
                 ):

    # project the 3d position to 2d space (the plane of the screen)
    position_2d = proj3d.proj_transform(
        position_3d[0], position_3d[1], position_3d[2], ax.get_proj())[:2]

   # plot the tick label in 2d space
    ax.text2D(position_2d[0], position_2d[1], label,
              fontsize=font_size,
              rotation=tick_label_angle,
              ha='center', va='center',
              zorder=z_order,
              transform=ax.transData
              )


'''
plot a tick on a three-dimensional axis

'''


def plot_3d_tick(ax, axis_direction, value, label, tick_length, tick_label_offset, tick_label_format, origin, length,
                 scale_factor=[1] * 3,
                 axis_origin=[0] * 3, font_size=const.default_font_size,
                 z_order=const.default_z_order,
                 color='black',
                 line_width=const.default_line_width,
                 tick_label_angle=const.default_tick_label_angle):

    if axis_direction == 0:

        # plot the tick line
        ax.plot(
            [gr.scale(value, origin[0], scale_factor[0])] * 2,
            [
                gr.scale((origin[1] + length[1] * axis_origin[0]
                         [0]), origin[1], scale_factor[1]),
                gr.scale((origin[1] + length[1] * axis_origin[0][0]) + tick_length[0] *
                         length[1], (origin[1] + length[1] * axis_origin[0][0]), scale_factor[1])
            ],
            [gr.scale((origin[2] + length[2] * axis_origin[0][1]),
                      origin[2], scale_factor[2])] * 2,
            color=color, linewidth=line_width, clip_on=False, zorder=z_order)

        # plot the tick label
        if label != None:

            draw_3d_text(ax, label,
                         [
                             gr.scale(value, origin[0], scale_factor[0]),
                             gr.scale((origin[1] + length[1] * axis_origin[0][0]) -
                                      tick_label_offset * length[1], origin[1], scale_factor[1]),
                             gr.scale((origin[2] + length[2] * axis_origin[0]
                                       [1]), origin[2], scale_factor[2])
                         ],
                         font_size=font_size,
                         z_order=z_order,
                         tick_label_angle=tick_label_angle
                         )

    elif axis_direction == 1:
        # plot the tick line
        ax.plot(
            [
                gr.scale((origin[0] + length[0] * axis_origin[1]
                         [0]), origin[0], scale_factor[0]),
                gr.scale((origin[0] + length[0] * axis_origin[1][0]) + tick_length[1] *
                         length[0], (origin[0] + length[0] * axis_origin[1][0]), scale_factor[0])
            ],
            [gr.scale(value, origin[1], scale_factor[1])] * 2,
            [gr.scale((origin[2] + length[2] * axis_origin[1][1]),
                      origin[2], scale_factor[2])] * 2,
            color=color, linewidth=line_width, clip_on=False, zorder=z_order)

        # plot the tick label
        if label != None:

            draw_3d_text(ax, label,
                         [
                             gr.scale((origin[0] + length[0] * axis_origin[1][0]) -
                                      tick_label_offset * length[0], origin[0], scale_factor[0]),
                             gr.scale(value, origin[1], scale_factor[1]),
                             gr.scale((origin[2] + length[2] * axis_origin[1]
                                       [1]), origin[2], scale_factor[2])
                         ],
                         font_size=font_size,
                         z_order=z_order,
                         tick_label_angle=tick_label_angle
                         )

    elif axis_direction == 2:

        # plot the tick line
        ax.plot(
            [
                gr.scale((origin[0] + length[0] * axis_origin[2]
                          [0]), origin[0], scale_factor[0]),
                gr.scale((origin[0] + length[0] * axis_origin[2][0]) + tick_length[2] *
                         length[0], (origin[0] + length[0] * axis_origin[2][0]), scale_factor[0])
            ],
            [gr.scale((origin[1] + length[1] * axis_origin[2][1]),
                      origin[1], scale_factor[1])] * 2,
            [gr.scale(value, origin[2], scale_factor[2])] * 2,
            color=color, linewidth=line_width, clip_on=False, zorder=z_order)

        # plot the tick label
        if label != None:

            draw_3d_text(ax, label,
                         [
                             gr.scale((origin[0] + length[0] * axis_origin[2][0]) -
                                      tick_label_offset * length[0], origin[0], scale_factor[0]),
                             gr.scale((origin[1] + length[1] * axis_origin[2]
                                       [1]), origin[1], scale_factor[1]),
                             gr.scale(value, origin[2], scale_factor[2])
                         ],
                         font_size=font_size,
                         z_order=z_order,
                         tick_label_angle=tick_label_angle
                         )
