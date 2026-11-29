"""Unit tests for Direction enum and angle calculations in pacframework.core.navigation.direction."""

import math

import pytest

from pacframework.core.navigation.direction import Direction


@pytest.mark.constraint("F-FW-NAVIGATION-MOVEMENT-001-C-003", hash="5661e")
def test_direction_from_angle_and_radians():
    # 0 deg -> EAST
    assert Direction.from_angle(angle_deg=0.0) == Direction.EAST
    assert Direction.from_angle(angle_deg=44.9) == Direction.EAST
    assert Direction.from_angle(angle_deg=359.9) == Direction.EAST
    assert Direction.from_angle(angle_deg=360.0) == Direction.EAST
    assert Direction.from_angle(angle_deg=720.0) == Direction.EAST

    # [45.0, 135.0) -> NORTH
    assert Direction.from_angle(angle_deg=45.0) == Direction.NORTH
    assert Direction.from_angle(angle_deg=90.0) == Direction.NORTH
    assert Direction.from_angle(angle_deg=134.9) == Direction.NORTH

    # [135.0, 225.0) -> WEST
    assert Direction.from_angle(angle_deg=135.0) == Direction.WEST
    assert Direction.from_angle(angle_deg=180.0) == Direction.WEST
    assert Direction.from_angle(angle_deg=224.9) == Direction.WEST

    # [225.0, 315.0) -> SOUTH
    assert Direction.from_angle(angle_deg=225.0) == Direction.SOUTH
    assert Direction.from_angle(angle_deg=270.0) == Direction.SOUTH
    assert Direction.from_angle(angle_deg=314.9) == Direction.SOUTH

    # Negative angles
    assert Direction.from_angle(angle_deg=-90.0) == Direction.SOUTH
    assert Direction.from_angle(angle_deg=-180.0) == Direction.WEST
    assert Direction.from_angle(angle_deg=-270.0) == Direction.NORTH

    # From Radians
    assert Direction.from_radians(angle_rad=0.0) == Direction.EAST
    assert Direction.from_radians(angle_rad=math.pi / 2) == Direction.NORTH
    assert Direction.from_radians(angle_rad=math.pi) == Direction.WEST
    assert Direction.from_radians(angle_rad=-math.pi / 2) == Direction.SOUTH


def test_direction_from_str_and_conversions():
    assert Direction.from_str(value="north") == Direction.NORTH
    assert Direction.from_str(value="NORTH") == Direction.NORTH
    assert Direction.from_str(value="up") == Direction.NORTH
    assert Direction.from_str(value="UP") == Direction.NORTH

    assert Direction.from_str(value="south") == Direction.SOUTH
    assert Direction.from_str(value="down") == Direction.SOUTH

    assert Direction.from_str(value="west") == Direction.WEST
    assert Direction.from_str(value="left") == Direction.WEST

    assert Direction.from_str(value="east") == Direction.EAST
    assert Direction.from_str(value="right") == Direction.EAST

    assert Direction.from_str(value=Direction.NORTH) == Direction.NORTH

    with pytest.raises(ValueError, match="Unknown direction string"):
        Direction.from_str(value="invalid_direction")

    # To angle and radians
    assert Direction.EAST.to_angle() == 0.0
    assert Direction.NORTH.to_angle() == 90.0
    assert Direction.WEST.to_angle() == 180.0
    assert Direction.SOUTH.to_angle() == 270.0

    assert Direction.EAST.to_radians() == 0.0
    assert Direction.NORTH.to_radians() == math.pi / 2
    assert Direction.WEST.to_radians() == math.pi
    assert Direction.SOUTH.to_radians() == -math.pi / 2
