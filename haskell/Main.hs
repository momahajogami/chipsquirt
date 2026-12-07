-- Demo — generates an HTML page showing all families and both modes.
-- Run: cabal run > demo.html && open demo.html

module Main where

import Chipsquirt

families :: [(String, Family)]
families =
    [ ("teal",    teal)
    , ("magenta", magenta)
    , ("amber",   amber)
    , ("violet",  violet)
    , ("slate",   slate)
    , ("forest",  forest)
    ]

modes :: [Mode]
modes = [Sine, Orbit]

sentences :: [String]
sentences = cycle
    [ "The browser as operating system."
    , "Eleven million lines you should know."
    , "Coding is writing, electrified."
    , "The file. The process. The pipe."
    , "Grothendieck rewrote algebraic geometry from scratch."
    , "Named for Chip Kidd."
    ]

header :: String
header = unlines
    [ "<!DOCTYPE html>"
    , "<html lang=\"en\"><head><meta charset=\"UTF-8\">"
    , "<title>Chipsquirt — Haskell Demo</title>"
    , "<style>"
    , "  body  { background: #fdfaf5; font-family: Georgia, serif; padding: 3rem 4rem; max-width: 800px; }"
    , "  h1   { font-size: 1.1rem; font-weight: normal; color: #bbb; margin-bottom: 3rem; letter-spacing: .08em; text-transform: uppercase; }"
    , "  .family { margin-bottom: 3rem; }"
    , "  .label  { font-size: 0.72rem; color: #ccc; font-family: monospace; margin-bottom: 0.2rem; }"
    , "  h2   { font-size: 1.5rem; font-weight: normal; margin: 0 0 0.1rem; }"
    , "  hr   { border: none; border-top: 1px solid #e8e0d4; margin: 2rem 0; }"
    , "</style></head><body>"
    , "<h1>Chipsquirt — Haskell</h1>"
    ]

main :: IO ()
main = do
    putStr header
    mapM_ renderFamily (zip families (chunks 2 sentences))
    putStrLn "</body></html>"
  where
    renderFamily ((name, fam), sents) = do
        putStrLn "<div class=\"family\">"
        mapM_ (renderMode name fam) (zip modes sents)
        putStrLn "</div><hr>"

    renderMode name fam (mode, sentence) = do
        let modeName = show mode
            colored  = colorize fam mode 1.2 sentence
        putStrLn $ "<p class=\"label\">" ++ name ++ " / " ++ modeName ++ "</p>"
        putStrLn $ "<h2>" ++ colored ++ "</h2>"

    chunks _ [] = []
    chunks n xs = take n xs : chunks n (drop n xs)
