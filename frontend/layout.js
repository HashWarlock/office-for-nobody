// Clawdi's Lanes — Isometric Arcade Layout
// All coordinates, depths, and asset paths managed here.
// Backend contract: area strings (breakroom, writing, error) UNCHANGED.

// Core rules:
// - Transparent assets (e.g. lane console) force .png, opaque prefer .webp
// - Depth by isometric Y: lower on screen = higher depth value
// - Manual depth overrides per sprite (same system as original)

const LAYOUT = {
  // === Game canvas ===
  game: {
    width: 1280,
    height: 720
  },

  // === Zone coordinates (area strings preserved — backend contract) ===
  areas: {
    door:        { x: 640, y: 580 },   // entry — bottom-center foreground
    writing:     { x: 290, y: 390 },   // lane console — top-left work zone
    researching: { x: 290, y: 390 },   // same zone as writing
    error:       { x: 1050, y: 260 },  // cabinet bank — top-right error zone
    breakroom:   { x: 640, y: 380 }    // claw machine row — center idle zone
  },

  // === Furniture: coordinates + depth (isometric scene) ===
  furniture: {
    // Claw machine (replaces sofa) — center idle zone
    clawMachine: {
      x: 590,
      y: 130,
      origin: { x: 0, y: 0 },
      depth: 10
    },

    // Lane console (replaces desk_v2) — transparent PNG forced
    laneConsole: {
      x: 218,
      y: 417,
      origin: { x: 0.5, y: 0.5 },
      depth: 1000
    },

    // Clawdi at console (replaces starWorking) — below lane console
    clawdiAtConsole: {
      x: 217,
      y: 333,
      origin: { x: 0.5, y: 0.5 },
      depth: 900,
      scale: 1.32
    },

    // Arcade cabinet bank (replaces serverroom) — top-right error zone
    arcadeCabBank: {
      x: 1021,
      y: 142,
      origin: { x: 0.5, y: 0.5 },
      depth: 2
    },

    // Tilt bug (replaces error_bug) — bounces between cabinets
    tiltBug: {
      x: 1007,
      y: 221,
      origin: { x: 0.5, y: 0.5 },
      depth: 50,
      scale: 0.9,
      pingPong: { leftX: 1007, rightX: 1111, speed: 0.6 }
    },

    // Score printer (replaces syncAnim) — foreground right
    scorePrinter: {
      x: 1157,
      y: 592,
      origin: { x: 0.5, y: 0.5 },
      depth: 40
    },

    // Token dispenser (replaces coffeeMachine) — center
    tokenDispenser: {
      x: 659,
      y: 397,
      origin: { x: 0.5, y: 0.5 },
      depth: 99
    },

    // Arcade decor (replaces plants — 3 slots)
    arcadeDecor: [
      { x: 565, y: 178, depth: 5 },
      { x: 230, y: 185, depth: 5 },
      { x: 977, y: 496, depth: 5 }
    ],

    // Neon poster (replaces poster)
    neonPoster: {
      x: 252,
      y: 66,
      depth: 4
    },

    // Trophy case (replaces flower)
    trophyCase: {
      x: 310,
      y: 405,
      origin: { x: 0.5, y: 0.5 },
      depth: 1100
    },

    // Arcade cat (replaces cat)
    arcadeCat: {
      x: 94,
      y: 557,
      origin: { x: 0.5, y: 0.5 },
      depth: 2000
    }
  },

  // === Plaque ===
  plaque: {
    x: 640,
    y: 720 - 36,
    width: 420,
    height: 44
  },

  // === Asset loading rules: which assets force PNG (transparent) ===
  forcePng: {
    lane_console: true  // Lane console must be transparent, force PNG
  },

  // === Total asset count (used for loading progress bar) ===
  totalAssets: 15
};
