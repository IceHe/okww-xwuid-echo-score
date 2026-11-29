"""Identify the selected Resonator from the Echo overview and its equipped slots."""

from functools import lru_cache
from pathlib import Path
import re

import cv2
import numpy as np

from echo_score import TEMPLATE_OPTIONS
from echo_text import simplify_echo_text


_STRIP_WIDTH = 115
_REFERENCE_HEIGHT = 768
_COST_TOTAL = re.compile(r"(?:COST)?\d{1,2}/\d{1,2}")
_TUNING_MARKERS = ("声骸强化", "强化并调谐", "已完成全部调谐", "EchoEnhancement")
_ROLE_TEMPLATES = {role: name for name, (role, _, _) in TEMPLATE_OPTIONS.items() if role != "default"}
_ROLE_NAMES = {name.split("-", 1)[0]: role for role, name in _ROLE_TEMPLATES.items()}
_RING_Y, _RING_X = np.indices((88, 88)) - 44
_RING_RADIUS = np.hypot(_RING_X, _RING_Y)
_RING = (32 < _RING_RADIUS) & (_RING_RADIUS < 45)
_UPPER_RIGHT = (_RING & (_RING_X > 0) & (_RING_Y < 0)).astype(np.float32)
_LOWER_LEFT = (_RING & (_RING_X < 0) & (_RING_Y > 0)).astype(np.float32)


@lru_cache(maxsize=1)
def _portrait_fingerprints():
    path = Path(__file__).with_name("echo_portrait_fingerprints.npz")
    with np.load(path, allow_pickle=False) as data:
        return tuple((role, texture.astype(np.float32), mask) for role, texture, mask in
                     zip(data["role_ids"], data["textures"], data["masks"]) if role in _ROLE_TEMPLATES)


def _selected_portrait(image):
    height, width = image.shape[:2]
    strip_width = round(_STRIP_WIDTH * height / _REFERENCE_HEIGHT)
    if not 0 < strip_width < width:
        return None
    strip = cv2.resize(image[:, -strip_width:, :3], (_STRIP_WIDTH, _REFERENCE_HEIGHT),
                       interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(strip, cv2.COLOR_BGR2GRAY)
    circles = cv2.HoughCircles(cv2.medianBlur(gray, 5), cv2.HOUGH_GRADIENT, 1.2, 65,
                              param1=80, param2=19, minRadius=27, maxRadius=36)
    if circles is None:
        return None

    blue, green, red = cv2.split(strip)
    gold = ((red > 125) & (green > 105) & (red > green * 1.014) & (green > blue * 1.25)).astype(np.float32)
    selection = np.minimum(
        cv2.filter2D(gold, -1, _UPPER_RIGHT, borderType=cv2.BORDER_CONSTANT),
        cv2.filter2D(gold, -1, _LOWER_LEFT, borderType=cv2.BORDER_CONSTANT),
    )
    candidates = []
    for x, y, _ in np.rint(circles[0]).astype(int):
        if not (23 <= x <= 62 and 85 <= y <= 679):
            continue
        # Circle fitting can move a few pixels when the capture is rescaled.
        # Check both gold arcs around the fitted center before committing to it.
        strength = round(float(selection[y - 7:y + 8, x - 7:x + 8].max()))
        if strength >= 14:
            candidates.append((strength, x, y))
    candidates.sort(reverse=True)
    if not candidates or (len(candidates) > 1 and candidates[0][0] < candidates[1][0] + 10):
        return None
    _, x, y = candidates[0]
    return gray[y - 28:y + 28, x - 28:x + 28] if 28 <= x < _STRIP_WIDTH - 28 else None


def _rank_portrait(portrait, remembered):
    texture = portrait.astype(np.float32)
    texture -= cv2.GaussianBlur(texture, (0, 0), 2)
    scores = {}
    for role, reference, mask in _portrait_fingerprints():
        scores[role] = max(_texture_score(texture, reference, mask, side) for side in (29, 32, 35, 38, 41))
    for role, reference in remembered.items():
        scores[role] = max(scores.get(role, -1), _texture_score(texture, reference, None, 40))
    return sorted(((score, role) for role, score in scores.items()), reverse=True)


def _texture_score(texture, reference, mask, side):
    reference = cv2.resize(reference, (side, side), interpolation=cv2.INTER_LINEAR)
    if mask is not None:
        mask = cv2.resize(mask, (side, side), interpolation=cv2.INTER_NEAREST)
    response = cv2.matchTemplate(texture, reference, cv2.TM_CCOEFF_NORMED, mask=mask)
    return float(np.max(np.where(np.isfinite(response), response, -1)))


def _head_sample(image):
    height, width = image.shape[:2]
    crop = image[round(height * .13):round(height * .36), round(width * .43):round(width * .57), :3]
    return cv2.resize(cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY), (48, 48), interpolation=cv2.INTER_AREA)


class EchoCharacterContext:
    def __init__(self):
        self.portraits = {}
        self.heads = {}
        self.reset()

    def reset(self):
        self.page = None
        self.role = None
        self.confirmations = 0

    def observe(self, image, boxes):
        """Return the slot's context template and whether to clear the previous item template."""
        if image is None:
            self.reset()
            return None, False
        height, width = image.shape[:2]
        labels = [(box.x / width, box.y / height, "".join(simplify_echo_text(box.name).split())) for box in boxes]
        titles = {label for x, y, label in labels if x < .30 and y < .12}
        overview = (any(_COST_TOTAL.fullmatch(label) for x, y, label in labels if .60 < x < .86 and y < .23)
                    and any(label == "替换" for x, y, label in labels if x < .28 and y > .83)
                    and ("声骸" in titles or any(label == "声骸推荐" for x, y, label in labels if x < .35 and y > .83)))
        if overview:
            if self.page != "overview":
                self.reset()
            self.page = "overview"
            portrait = _selected_portrait(image)
            role, reliable_portrait = self._identify(image, portrait) if portrait is not None else (None, False)
            self.confirmations = self.confirmations + 1 if role is not None and role == self.role else int(role is not None)
            self.role = role
            if self.confirmations >= 3 and reliable_portrait:
                self.heads[role] = _head_sample(image)
            return None, True

        if "共鸣者" in titles:
            named_roles = {_ROLE_NAMES[label] for x, y, label in labels if x < .39 and y < .32 and label in _ROLE_NAMES}
            if len(named_roles) == 1 and (portrait := _selected_portrait(image)) is not None:
                reference = portrait.astype(np.float32)
                reference -= cv2.GaussianBlur(reference, (0, 0), 2)
                self.portraits[named_roles.pop()] = reference[8:48, 8:48].copy()
            self.reset()
            return None, True

        if titles.intersection({"背包", "声骸背包", "替换声骸"}):
            self.reset()
            return None, True
        equipped_slot = (any(label == "卸下" for x, y, label in labels if x > .66 and y > .68)
                         and any(label in {"声骸技能", "合鸣效果"} for x, y, label in labels if x > .65))
        tuning = any(marker in label for _, _, label in labels for marker in _TUNING_MARKERS)
        if self.confirmations >= 2 and (equipped_slot or (self.page in {"detail", "tuning"} and tuning)):
            self.page = "detail" if equipped_slot else "tuning"
            return _ROLE_TEMPLATES[self.role], False
        self.reset()
        return None, False

    def _identify(self, image, portrait):
        ranked = _rank_portrait(portrait, self.portraits)
        if not ranked:
            return None, False
        score, role = ranked[0]
        margin = score - ranked[1][0] if len(ranked) > 1 else score
        if score >= .57 and margin >= .16:
            return role, True
        # The rendered head can confirm a weaker portrait match for a role
        # already seen in this session. A head alone does not select a role.
        if score >= .49 and margin >= .05 and role in self.heads:
            response = cv2.matchTemplate(_head_sample(image), self.heads[role], cv2.TM_CCOEFF_NORMED)
            if response[0, 0] >= .94:
                return role, False
        return None, False
