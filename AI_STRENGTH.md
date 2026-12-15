# How strong the detector is, and how to make it stronger

Short answer: **no product can block every adult page, and no model can see
every soft picture.** This page says what we do, what we miss, and how to make
the numbers better. It is written so an investor can check it.

## What the product does today

Four layers work together. Each one covers a gap of the others.

| Layer | What it reads | What it cannot do |
| --- | --- | --- |
| Curated list (150 sites) | The site name | A site that is not listed |
| Big ruleset (501,245 sites) | The site name | A new site, a video site with a random name |
| Adult words (12) | The address | A page with a clean address, e.g. `imgur.com/a/xyz` |
| AI model (NudeNet) | The picture, on your device | A picture with no explicit label (some art, some swimwear) |

The AI is the only layer that reads the **content**. A page with no word and no
list entry is still caught when its pictures are explicit.

## Where the AI is weak

The model looks at one 320 x 320 view of the picture. So it can miss:

- a small nude area inside a big photo, for example a group scene;
- drawings, cartoons and pixel art;
- very dark pictures and heavy grain;
- soft porn that shows no label class: a bikini, a wet shirt, a sitting pose.

The 12 adult words and the two lists give the second and third chance.

## Four free ways to make it stronger

1. **Tile scan (next step).** Cut the picture into 4 tiles and read each tile
   plus the full picture. Take the highest score. This finds small areas.
   Cost: about 3 to 5 times the time of one pass.
2. **More frames.** A video shows one poster today. Read 3 frames of a playing
   video instead.
3. **A second model.** A small classifier trained on "suggestive" pictures
   catches what the label model has no class for. It must be free and
   redistributable, like NudeNet.
4. **A measured test set.** 200 pictures, half adult and half safe, taken from
   open datasets. Count the misses and the false blocks. Then we can say
   "we catch 94 of 100", not "we catch all". Investors trust a number.

## What never to promise

- "Blocks every adult site on the internet." New sites appear every day, and a
  page can hide a picture in many ways.
- "100% accurate AI." No model is.

What we can promise, and measure: the four layers above, on your device, with
no account and no upload, plus a published miss rate from the test set.
