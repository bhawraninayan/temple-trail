// Stand-in for @remotion/google-fonts (blocked offline): returns our local Hindi font family.
export const loadFont = (..._a: any[]) => ({ fontFamily: "HindiBold", waitUntilDone: () => Promise.resolve() });
