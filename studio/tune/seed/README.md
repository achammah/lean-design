# The public seed of Tune
The studio's own 24 designs: 4 sets of 6 (dashboard, table of records, form, plans page).
Each page comes from the studio's own templates in tune/planted/templates, never from an outside product.
Inside a set the 6 designs show the same content: clean, three with one planted fault, two with two faults.
The three faults of a set are of three different rules; pool.json lists the rules of each design.
tune/make_seed.py draws the pages in headless WebKit (tune/seed_render.js) and saves JPEG files under pics/.
Each picture was read once by the studio's engine; readings.json holds score, verdicts and marks.
Run twice, the script keeps every picture and reading it already has.
The server uses this folder only when data/tune/pool.json does not exist; it never writes here.
A person's picks and weights go to their own folder under the data folder.
