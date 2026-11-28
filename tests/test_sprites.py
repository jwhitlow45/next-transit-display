import unittest

from modules.sprites import (
    _SECOND_FRAMES_BY_NAME,
    SPRITE_COLOR_LEGEND,
    SPRITES_BY_NAME,
    AnimationDirection,
    build_convoy,
    draw_convoy,
    validate_second_frame,
    validate_sprite,
)
from tests.fakes import FakeCanvas


class SpriteNamesTest(unittest.TestCase):
    def test_names_match_the_animation_contract(self):
        # publishers send these names in convoy requests, so renaming or removing one breaks contract v1
        self.assertEqual(
            list(SPRITES_BY_NAME),
            [
                "BUS",
                "STREETCAR",
                "SUBWAY_CAR",
                "GHOST_BUS",
                "PUMPKIN_COACH",
                "HEARSE",
                "BAT",
                "CHICKEN_JOCKEY",
                "PIG",
                "COW",
                "CREEPER",
                "TURKEY",
                "MAYFLOWER",
                "PUMPKIN_PIE",
                "AUTUMN_LEAF",
                "WATER_DROP",
                "ROCKY_ANGRY",
                "TUMBLEWEED",
                "CACTUS",
                "ROCKY_HAPPY",
                "WATER_DROP_HAPPY",
                "RUDOLPH",
                "REINDEER",
                "SLEIGH",
                "GIFT",
                "FIREWORK",
                "GOLD_ROCKET",
                "CORK",
                "PARTY_BUS",
                "SNOWFLAKE",
                "SNOWBOARDER",
                "SNOWMAN",
                "DOVE",
                "DOVE_UP",
                "DOVE_DOWN",
                "LANTERN",
                "DRAGON",
                "CUPID_ARROW",
                "LOVE_TRAIN",
                "ROSE",
                "HEART",
                "SHAMROCK",
                "LEPRECHAUN",
                "GOLD_COIN",
                "GOLD_COIN_EDGE",
                "UPSIDE_DOWN_BUS",
                "UPSIDE_DOWN_STREETCAR",
                "UPSIDE_DOWN_SUBWAY_CAR",
                "BUNNY",
                "EGG",
                "CHICK",
                "PRIDE_FLAG",
                "RAINBOW_BUS",
                "RAINBOW_STREETCAR",
                "FIREWORK_USA",
                "ROCKET",
                "EAGLE",
                "DUMP_TRUCK",
                "CEMENT_MIXER",
                "EXCAVATOR",
                "BLUE_ANGEL",
                "NAVY_SHIP",
            ],
        )


class ValidateSpriteTest(unittest.TestCase):
    def test_every_registered_sprite_is_valid(self):
        for sprite_name, sprite in SPRITES_BY_NAME.items():
            with self.subTest(sprite_name):
                validate_sprite(sprite_name, sprite)

    def test_rejects_more_than_seven_rows(self):
        with self.assertRaisesRegex(ValueError, "TALL"):
            validate_sprite("TALL", ["R"] * 8)

    def test_rejects_ragged_rows(self):
        with self.assertRaisesRegex(ValueError, "RAGGED"):
            validate_sprite("RAGGED", ["RR", "R"])

    def test_rejects_characters_missing_from_the_legend(self):
        with self.assertRaisesRegex(ValueError, "UNKNOWN"):
            validate_sprite("UNKNOWN", ["R?"])

    def test_every_second_frame_is_valid_and_belongs_to_a_sprite(self):
        for sprite_name, second_frame in _SECOND_FRAMES_BY_NAME.items():
            with self.subTest(sprite_name):
                validate_second_frame(sprite_name, SPRITES_BY_NAME[sprite_name], second_frame)

    def test_rejects_a_second_frame_of_another_size(self):
        # a convoy's layout comes from each sprite's first frame, so a second frame must not change its size
        with self.assertRaisesRegex(ValueError, "SHIFTY"):
            validate_second_frame("SHIFTY", ["RR", "RR"], ["RRR", "RRR"])
        with self.assertRaisesRegex(ValueError, "SHIFTY"):
            validate_second_frame("SHIFTY", ["RR", "RR"], ["RR"])


class BuildConvoyTest(unittest.TestCase):
    def test_leading_sprite_is_rightmost_driving_left_to_right(self):
        convoy = build_convoy(("BUS", "STREETCAR"), AnimationDirection.LEFT_TO_RIGHT)
        self.assertEqual(convoy.frames[-1], (tuple(SPRITES_BY_NAME["BUS"]),))
        self.assertEqual(convoy.frames[0], (tuple(SPRITES_BY_NAME["STREETCAR"]),))

    def test_leading_sprite_is_leftmost_and_mirrored_driving_right_to_left(self):
        convoy = build_convoy(("BUS", "STREETCAR"), AnimationDirection.RIGHT_TO_LEFT)
        self.assertEqual(convoy.frames[0], (tuple(row[::-1] for row in SPRITES_BY_NAME["BUS"]),))

    def test_an_animated_sprite_brings_both_frames_mirrored_alike(self):
        convoy = build_convoy(("BAT",), AnimationDirection.RIGHT_TO_LEFT)
        self.assertEqual(
            convoy.frames[0],
            (
                tuple(row[::-1] for row in SPRITES_BY_NAME["BAT"]),
                tuple(row[::-1] for row in _SECOND_FRAMES_BY_NAME["BAT"]),
            ),
        )

    def test_layout_spans_sprites_and_six_pixel_gaps(self):
        convoy = build_convoy(("BUS", "STREETCAR"), AnimationDirection.LEFT_TO_RIGHT)
        streetcar_width = len(SPRITES_BY_NAME["STREETCAR"][0])
        bus_width = len(SPRITES_BY_NAME["BUS"][0])
        self.assertEqual(convoy.x_offsets, (0, streetcar_width + 6))
        self.assertEqual(convoy.width, streetcar_width + 6 + bus_width)
        self.assertEqual(convoy.height, 7)

    def test_is_cached(self):
        self.assertIs(
            build_convoy(("BAT",), AnimationDirection.LEFT_TO_RIGHT),
            build_convoy(("BAT",), AnimationDirection.LEFT_TO_RIGHT),
        )


class DrawConvoyTest(unittest.TestCase):
    def test_sprites_rest_on_the_road_line(self):
        canvas = FakeCanvas()
        convoy = build_convoy(("BUS",), AnimationDirection.LEFT_TO_RIGHT)
        draw_convoy(canvas, convoy, 10, road_y_pos=20)
        # the bus's wheels are its bottom row, "..KK......KK..", one pixel above the road line
        self.assertEqual(canvas.pixels[(12, 19)], SPRITE_COLOR_LEGEND["K"])
        self.assertNotIn((12, 20), canvas.pixels)
        self.assertEqual(min(y for _, y in canvas.pixels), 13)

    def test_short_sprites_keep_their_transparent_rows(self):
        canvas = FakeCanvas()
        draw_convoy(canvas, build_convoy(("BAT",), AnimationDirection.LEFT_TO_RIGHT), 0, road_y_pos=20)
        # the bat's bottom three rows are empty, so it flies three pixels above the road
        self.assertEqual(max(y for _, y in canvas.pixels), 16)

    def test_thanksgiving_leaf_flies_and_pie_rides_low(self):
        canvas = FakeCanvas()
        draw_convoy(canvas, build_convoy(("AUTUMN_LEAF",), AnimationDirection.LEFT_TO_RIGHT), 0, road_y_pos=20)
        # the leaf's bottom two rows are empty, so it blows along two pixels above the road
        self.assertEqual(max(y for _, y in canvas.pixels), 17)
        canvas = FakeCanvas()
        draw_convoy(canvas, build_convoy(("PUMPKIN_PIE",), AnimationDirection.LEFT_TO_RIGHT), 0, road_y_pos=20)
        # the pie slice is five rows, so it sits on the road two rows lower than a full-height sprite's top
        self.assertEqual((min(y for _, y in canvas.pixels), max(y for _, y in canvas.pixels)), (15, 19))

    def test_rocky_drives_on_the_road_and_the_water_drop_hops(self):
        for sprite_name in ("ROCKY_ANGRY", "ROCKY_HAPPY"):
            with self.subTest(sprite_name):
                canvas = FakeCanvas()
                draw_convoy(canvas, build_convoy((sprite_name,), AnimationDirection.LEFT_TO_RIGHT), 0, road_y_pos=20)
                # his wheels are his bottom row, one pixel above the road line
                self.assertEqual(max(y for _, y in canvas.pixels), 19)
        for sprite_name in ("WATER_DROP", "WATER_DROP_HAPPY"):
            with self.subTest(sprite_name):
                canvas = FakeCanvas()
                draw_convoy(canvas, build_convoy((sprite_name,), AnimationDirection.LEFT_TO_RIGHT), 0, road_y_pos=20)
                # the drop's bottom row is empty, so it hops one pixel above the wheels' row
                self.assertEqual(max(y for _, y in canvas.pixels), 18)

    def test_an_animated_sprite_alternates_its_frames_and_a_still_one_stays_put(self):
        def pixels(sprite_name, frame_index):
            canvas = FakeCanvas()
            convoy = build_convoy((sprite_name,), AnimationDirection.LEFT_TO_RIGHT)
            draw_convoy(canvas, convoy, 0, road_y_pos=20, frame_index=frame_index)
            return canvas.pixels

        self.assertNotEqual(pixels("BAT", 0), pixels("BAT", 1))
        self.assertEqual(pixels("BAT", 0), pixels("BAT", 2))
        self.assertEqual(pixels("BUS", 0), pixels("BUS", 1))

    def test_april_fools_vehicles_are_the_normal_ones_upside_down(self):
        for sprite_name in ("BUS", "STREETCAR", "SUBWAY_CAR"):
            with self.subTest(sprite_name):
                self.assertEqual(SPRITES_BY_NAME[f"UPSIDE_DOWN_{sprite_name}"], SPRITES_BY_NAME[sprite_name][::-1])


if __name__ == "__main__":
    unittest.main()
