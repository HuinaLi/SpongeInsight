# SpongeInsight

LLM-assisted cryptanalysis of sponge-based hash functions, with independently verifiable results.

## Releases

- [Practical SFS Collision for 5-round Xoodyak-Hash](xoodyak/xoodyak-5r-sfs-collision/README.md)
- Tag: `xoodyak-5r-sfs-v1.0.0`
- Result: trail weight 324, active chi columns `(122,16,12,8,4)`, torus translation `(x,z)=(3,18)`

- [Practical SFS Collisions for 4-round Xoodyak-Hash](xoodyak/xoodyak-4r-sfs-collision/README.md)
- Tag: `xoodyak-4r-sfs-v1.0.0`
- Main result: trail weight 308, active chi columns `(123,17,11,3)`
- Supplementary result: trail weight 352, active chi columns `(120,29,16,11)`

The published results are reduced-round semi-free-start collisions under publicly recorded common initial states. They are not collisions for the full 12-round Xoodyak-Hash specification.
