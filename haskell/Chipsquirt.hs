-- Chipsquirt — per-letter color tinting for HTML headers.
-- Named for Chip Kidd, who understood that design is not decoration.
--
-- Each letter gets its own shade — all within the same dark hue family,
-- shifting by a mathematical rule. Barely perceptible at a glance.
-- Quietly alive on inspection.
--
-- This module implements the two pure modes: Sine and Orbit.
-- Their color at position i depends only on i — no random state required.

module Chipsquirt
  ( Family (..)
  , Mode   (..)
  , teal, magenta, amber, violet, slate, forest
  , colorize
  , applyToHeaders
  ) where

import Data.Char   (isSpace)
import Data.List   (intercalate)
import Text.Printf (printf)


-- ── Constants ─────────────────────────────────────────────────────────────────

phi, phi2, freq :: Double
phi  = 1.6180339887   -- golden ratio
phi2 = 2.6180339887   -- φ + 1
freq = 0.45


-- ── Types ─────────────────────────────────────────────────────────────────────

data Family = Family
  { hueCentre   :: !Double   -- center hue, degrees
  , hueDrift    :: !Double   -- max hue deviation
  , saturation  :: !Double   -- saturation, percent
  , lightCentre :: !Double   -- center lightness, percent
  , lightRange  :: !Double   -- lightness oscillation range
  } deriving (Show)

data Mode = Sine | Orbit
  deriving (Show, Eq)


-- ── Color families ────────────────────────────────────────────────────────────

teal, magenta, amber, violet, slate, forest :: Family
teal    = Family 172 12 70 28 8   -- oceanic, cool
magenta = Family 312 10 65 26 8   -- warm, pressured
amber   = Family  36  8 75 28 8   -- candlelit, ancient
violet  = Family 268 14 60 26 8   -- nocturnal, mathematical
slate   = Family 215  8 40 28 8   -- formal, lapidary
forest  = Family 140 10 60 25 8   -- earthy, patient


-- ── Color math ────────────────────────────────────────────────────────────────

clamp :: Double -> Double -> Double -> Double
clamp lo hi = max lo . min hi

-- HSL (degrees, percent, percent) → (R, G, B) each in [0, 255]
hslToRgb :: Double -> Double -> Double -> (Int, Int, Int)
hslToRgb h s l = (chan r, chan g, chan b)
  where
    s' = s / 100
    l' = l / 100
    c  = (1 - abs (2 * l' - 1)) * s'
    h' = (fmod h 360) / 60
    x  = c * (1 - abs (fmod h' 2 - 1))
    m  = l' - c / 2
    (r, g, b) = sector (floor h' :: Int)
    sector 0 = (c, x, 0)
    sector 1 = (x, c, 0)
    sector 2 = (0, c, x)
    sector 3 = (0, x, c)
    sector 4 = (x, 0, c)
    sector _ = (c, 0, x)
    chan v    = round ((v + m) * 255)
    fmod a n  = a - fromIntegral (floor (a / n) :: Int) * n

-- HSV (degrees, [0,1], [0,1]) → (R, G, B) each in [0, 255]
hsvToRgb :: Double -> Double -> Double -> (Int, Int, Int)
hsvToRgb h s v = (chan r, chan g, chan b)
  where
    h' = (fmod h 360) / 60
    c  = v * s
    x  = c * (1 - abs (fmod h' 2 - 1))
    m  = v - c
    (r, g, b) = sector (floor h' :: Int)
    sector 0 = (c, x, 0)
    sector 1 = (x, c, 0)
    sector 2 = (0, c, x)
    sector 3 = (0, x, c)
    sector 4 = (x, 0, c)
    sector _ = (c, 0, x)
    chan v'   = round ((v' + m) * 255)
    fmod a n  = a - fromIntegral (floor (a / n) :: Int) * n


-- ── Per-letter color ──────────────────────────────────────────────────────────

-- Given a letter index i and a phase, compute the CSS color string.
letterColor :: Family -> Mode -> Double -> Int -> String
letterColor f Sine phase i =
    let h = hueCentre f + hueDrift f   * sin (fromIntegral i * freq * 0.71 + phase)
        l = clamp 10 45 $
            lightCentre f + lightRange f * sin (fromIntegral i * freq + phase + 1.0)
        (r, g, b) = hslToRgb h (saturation f) l
    in printf "rgb(%d,%d,%d)" r g b

letterColor f Orbit phase i =
    let h = hueCentre f + hueDrift f * sin (fromIntegral i * freq + phase)
        s = clamp 0 1    $ saturation f / 100 + 0.18 * sin (fromIntegral i * freq * phi  + phase + 1.1)
        v = clamp 0.08 0.6 $               0.30 + 0.18 * sin (fromIntegral i * freq * phi2 + phase + 2.3)
        (r, g, b) = hsvToRgb h s v
    in printf "rgb(%d,%d,%d)" r g b


-- ── Colorizer ─────────────────────────────────────────────────────────────────

escHtml :: Char -> String
escHtml '&' = "&amp;"
escHtml '<' = "&lt;"
escHtml '>' = "&gt;"
escHtml c   = [c]

-- Colorize a plain text string, returning an HTML string of <span> elements.
-- phase is typically in [0, 2π]; vary it between calls for visual diversity.
colorize :: Family -> Mode -> Double -> String -> String
colorize fam mode phase = go 0
  where
    go _ []     = []
    go i (c:cs)
      | isSpace c = c : go i cs
      | otherwise =
          let color   = letterColor fam mode phase i
              escaped = concatMap escHtml [c]
          in concat ["<span style=\"color:", color, "\">", escaped, "</span>"]
             ++ go (i + 1) cs


-- ── HTML application ──────────────────────────────────────────────────────────

-- Apply colorize to the content of every occurrence of `tag` in an HTML string.
-- Simple and correct for well-formed, non-nested, non-attributed headers.
applyToHeaders :: Family -> Mode -> Double -> String -> [String] -> String
applyToHeaders fam mode phase html tags = foldr applyTag html tags
  where
    applyTag tag src =
        let open  = "<" ++ tag ++ ">"
            close = "</" ++ tag ++ ">"
        in replaceBetween open close src
    replaceBetween open close src =
        case breakOn open src of
            Nothing       -> src
            Just (pre, rest) ->
                case breakOn close rest of
                    Nothing         -> src
                    Just (inner, post) ->
                        pre ++ open ++ colorize fam mode phase inner
                            ++ close ++ replaceBetween open close post
    breakOn needle haystack = go haystack
      where
        n = length needle
        go [] = Nothing
        go s@(_:t)
          | take n s == needle = Just ([], drop n s)
          | otherwise =
              case go t of
                Nothing        -> Nothing
                Just (pre, suf) -> Just (head s : pre, suf)
