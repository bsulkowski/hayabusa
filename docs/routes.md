# Hayabusa – example routes

*[Wersja polska](routes_pl.md)*

Example routes in the [reference model](board.md#reference-model), checked and drawn by [a script](../tools/README.md). In the figures the dashed line is the orbital movement, the arrow the ship's own movement, the pink streak the plasma exhaust of a velocity change (against the change), the green circle the ship at the end of each round and the light blue one the Earth in successive rounds. The corners of ring 2 fall on the odd hours of a clock face, so the Earth's position is given as an hour. Belt hexes are named as in random placement: 11/5 is sector 11, hex 5. Braking is a velocity change of 1 against the direction of motion.

## From the Earth to the belt

The ship is on the Earth's station space, and this round the Earth is at 1 o'clock. Target: hex 11/5.

![Route from the Earth to hex 11/5](images/route-earth-belt.png)

| Round | Start of the turn | Before moving | Move | After moving | Fuel |
|-------|-------------------|---------------|------|--------------|------|
| 1 | back to the Earth's hex | +1 away from the Sun | to ring 3 | – | 1 |
| 2 | orbital movement by 1 hex | – | to hex 12/1 | – | 1 |
| 3 | – | – | to hex 11/5 | braking, the ship is docked | 2 |

One velocity change at the start and one at the end: 3 rounds, 2 units of fuel. With the Earth at 11 o'clock the same flight in the same time costs 3, at 3 o'clock 4, and with the Earth anywhere else it takes longer. The favourable position comes round every 6 rounds.

## From the Earth to the belt, faster

The same start, but a target further out: hex 11/6, on the outer ring of the belt. At speed 1 the flight takes 4 rounds for 2 units of fuel, at speed 2 – 3 rounds for 4.

![Route from the Earth to hex 11/6 at speed 2](images/route-earth-belt-fast.png)

| Round | Start of the turn | Before moving | Move | After moving | Fuel |
|-------|-------------------|---------------|------|--------------|------|
| 1 | back to the Earth's hex | +1 away from the Sun | to ring 3 | – | 1 |
| 2 | orbital movement by 1 hex | +1 away from the Sun, speed 2 | to hex 11/5 | – | 2 |
| 3 | – | braking | to hex 11/6 | braking, the ship is docked | 4 |

## From the belt to the Earth

The ship is on hex 11/5, and this round the Earth is at 3 o'clock – behind the ship, and catching up.

![Route from hex 11/5 to the Earth](images/route-belt-earth.png)

| Round | Start of the turn | Before moving | Move | After moving | Fuel |
|-------|-------------------|---------------|------|--------------|------|
| 1 | – | +1 towards the Sun | to hex 12/1 | – | 1 |
| 2 | – | – | to ring 3 | – | 1 |
| 3 | orbital movement by 1 hex | – | to ring 2, 11 o'clock – the Earth's hex | braking, the ship is docked | 2 |

When the Earth is elsewhere, the ship has to wait in the belt or pay more fuel. Number of rounds including waiting:

| Earth at the start | For 2 units | Fastest, up to 4 units |
|--------------------|-------------|------------------------|
| 3 o'clock | 3 | 3 |
| 5 o'clock | 4 | 4 |
| 7 o'clock | 5 | 4 |
| 9 o'clock | 6 | 5 |
| 11 o'clock | 7 | 6 |
| 1 o'clock | 8 | 3 |

The Earth is just passing the ship (1 o'clock). The cheapest option would be to wait 5 rounds for the next window – or to pay more and chase it:

![Chasing the Earth from hex 11/5 with the Earth at 1 o'clock](images/route-belt-earth-fast.png)

| Round | Start of the turn | Before moving | Move | After moving | Fuel |
|-------|-------------------|---------------|------|--------------|------|
| 1 | – | +1 towards the Sun | to hex 11/2 | – | 1 |
| 2 | – | +1, turning | to ring 3 | – | 2 |
| 3 | orbital movement by 1 hex | – | to ring 2, 10 o'clock | – | 2 |
| 4 | orbital movement by 2 hexes, to 8 o'clock | – | to ring 2, 7 o'clock – the Earth's hex | braking, the ship is docked | 3 |

4 rounds for 3 units instead of 8 rounds for 2 (for 4 units – 3 rounds).

The Earth is far ahead of the ship (9 o'clock) and has to go round the Sun. Instead of waiting, the ship goes to meet it – along the belt, against the orbital motion:

![Return from hex 11/5 to meet the Earth at 9 o'clock](images/route-belt-earth-meet.png)

| Round | Start of the turn | Before moving | Move | After moving | Fuel |
|-------|-------------------|---------------|------|--------------|------|
| 1 | – | +1 along the belt, towards sector 12 | to hex 12/3 | – | 1 |
| 2 | – | – | to hex 12/4 | – | 1 |
| 3 | – | +1, turning towards the Sun | to hex 1/1 | – | 2 |
| 4 | – | – | to ring 3 | – | 2 |
| 5 | orbital movement by 1 hex | – | to ring 2, 1 o'clock – the Earth's hex | braking, the ship is docked | 3 |

5 rounds for 3 units – a round sooner than with waiting, for one unit more.

## Within the belt, two sectors on

From hex 11/5 to hex 9/2. The belt stands still on the board, so this is ordinary vector movement.

![Route from hex 11/5 to hex 9/2](images/route-belt-near.png)

| Round | Before moving | Move | After moving | Fuel |
|-------|---------------|------|--------------|------|
| 1 | +1 towards sector 10 | to hex 11/2 | – | 1 |
| 2–4 | – | to hexes 11/1, 10/2, 10/1 | – | 1 |
| 5 | – | to hex 9/2 | braking, the ship is docked | 2 |

5 rounds, 2 units of fuel.

## Within the belt, faster

From hex 11/5 to hex 8/5, further the same way. At speed 1 the flight takes 6 rounds for 2 units of fuel, at speed 2 – 4 rounds for 4.

![Route from hex 11/5 to hex 8/5 at speed 2](images/route-belt-near-fast.png)

| Round | Before moving | Move | After moving | Fuel |
|-------|---------------|------|--------------|------|
| 1 | +1 towards sector 10 | to hex 11/2 | – | 1 |
| 2 | +1 the same way, speed 2 | to hex 10/2 | – | 2 |
| 3 | – | to hex 9/2 | – | 2 |
| 4 | braking | to hex 8/5 | braking, the ship is docked | 4 |

## To the far side of the belt

From hex 11/5 to hex 5/2, on the other side of the Sun. The ship falls towards the Sun, and the rings of Mars and the Earth, which go round the Sun faster, carry it to the other side.

![Route from hex 11/5 to hex 5/2](images/route-belt-far.png)

| Round | Start of the turn | Before moving | Move | After moving | Fuel |
|-------|-------------------|---------------|------|--------------|------|
| 1 | – | +1 towards the Sun | to hex 12/1 | – | 1 |
| 2 | – | – | to ring 3 | – | 1 |
| 3 | orbital movement by 1 hex | – | to ring 2, 11 o'clock | – | 1 |
| 4 | orbital movement by 2 hexes, to 9 o'clock | – | to ring 2, 8 o'clock | – | 1 |
| 5 | orbital movement by 2 hexes, to 6 o'clock | – | to ring 3 | – | 1 |
| 6 | orbital movement by 1 hex | – | to hex 5/2 | braking, the ship is docked | 2 |

6 rounds, 2 units of fuel: one velocity change at the start and one at the end. The ship's own velocity stays the same for the whole route – the turn comes from the orbital movement. Without leaving the belt, the same route takes 12 rounds with 4 units of fuel, 9 with 6 and 8 with 8.
