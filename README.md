# Popstars

An ice pop shop you can order from in under a minute.

**Live:** https://popstars-shop.vercel.app

Drag through the cream, pick a flavour, fill a box of six and send the order on WhatsApp with the pickup time already written.

Every pop was modelled and rendered in Blender with Python. The five flavours are five different recipes, so they do not share a shape: strawberry slices, mango with passion fruit seeds, coconut dipped in chocolate, marbled blackberry and chopped pistachio. The same models make the box, the street posters and the photos on ice.

- `src/` is the site: plain JavaScript, Vite and a three.js cream you can drag.
- `blender/pops.py` builds the pops, `blender/scenes.py` sets up each photo.

Popstars is a concept brand. The ordering works, the shop is not real yet.

```
npm install
npm run dev
```

Designed and built by [Juan José Holguín](https://holguin.vercel.app).
