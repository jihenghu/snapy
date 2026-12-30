Implicit Solver Module
======================

.. module:: snapy

Classes
-------

ImplicitOptions
~~~~~~~~~~~~~~~

.. class:: ImplicitOptions

   Implicit solver configuration options.

   .. staticmethod:: from_yaml(filename: str, verbose: bool = False) -> ImplicitOptions | None

      Load ImplicitOptions from a YAML file.

      :param filename: Path to YAML file
      :type filename: str
      :param verbose: Enable verbose output
      :type verbose: bool, optional
      :return: ImplicitOptions loaded from file, or ``None`` when the file sets
               no implicit scheme (``integration/implicit-scheme`` absent or 0;
               ``implicit-advection-cfl`` or ``shear-cfl`` then raise)
      :rtype: ImplicitOptions or None

   .. method:: scheme() -> int
               scheme(value: int) -> ImplicitOptions

      Get or set the implicit scheme. From YAML it is ``integration/implicit-scheme``;
      ``0`` there means no implicit correction at all (``from_yaml`` returns ``None``).

      :return: ``0`` (none), ``1`` (vertical implicit correction, 3x3 blocks) or
               ``9`` (vertical implicit correction, 5x5 blocks)
      :rtype: int

   .. method:: type() -> str

      Name of the current scheme (read-only).

      :return: ``"none"``, ``"vic-partial"`` or ``"vic-full"``; any other
               ``scheme`` raises
      :rtype: str

   .. method:: advection_cfl() -> float
               advection_cfl(value: float) -> ImplicitOptions

      Get or set the advective Courant number of the x1 time-step bound when
      the implicit scheme has removed the acoustic one there:
      ``dt <= advection_cfl * dx1 / |v1|``. It applies only when the grid has
      more than one cell in x2 or x3; a 1-D column keeps the acoustic bound.
      From YAML it is ``integration/implicit-advection-cfl``; it must be finite
      and > 0.

      :return: Advective Courant number (default 1.0)
      :rtype: float

   .. method:: shear_cfl() -> float
               shear_cfl(value: float) -> ImplicitOptions

      Get or set the Courant number of an extra time-step bound at each x1 face
      across which a horizontal wind component ``v`` jumps by at least the
      face sound speed ``cs``: ``dt <= shear_cfl * cs * dx / (|v_lo| * |v_hi|)``,
      with ``dx`` the cell width in that horizontal direction. From YAML it is
      ``integration/shear-cfl``; it must be finite and >= 0, and 0 switches the
      bound off.

      :return: Shear Courant number (default 0.0)
      :rtype: float

   .. method:: net_flux() -> str
               net_flux(value: str) -> ImplicitOptions

      Get or set the net-flux column solve, from YAML
      ``integration/vic-net-flux``. A prototype, for tests on CPU. One net
      transfer per face carries the mass of every gas, the heat and the
      tangential momentum, and replaces the explicit transfer of the stage. A
      cell cannot lose more of a gas than it holds. The values differ in the
      composition, enthalpy and tangential velocity of a face:

      - ``donor``: the explicit flux's own, and the donor cell's where the net
        flux reverses or the explicit flux is almost zero;
      - ``flux-recon``: the same, with the reconstructed face state instead of
        the donor cell's;
      - ``recon``: the reconstructed face state on every face.

      ``donor`` runs with ``implicit-scheme`` 1 or 9, the other two with 1
      only. **Schemes 1 and 9 are then the same solve and give the same
      result.** The tangential velocity of a face is fixed before the solve, so
      the two tangential momentum rows of the 5x5 system drop out exactly. This
      differs from scheme 9 with the key off, which moves the horizontal wind
      with the mean vertical flow implicitly: here that transport is explicit.
      In column tests it is stable up to a vertical Courant number
      ``|w| dt / dx1`` of 1.43. The default ``implicit-advection-cfl`` of 1
      keeps the step below that; a larger value than 1.43 is not refused. This
      choice is provisional.

      With ``donor`` it also runs on a cubed sphere (``gnomonic-equiangle``
      with ``layout: cubed-sphere``). The face areas and cell volumes enter the
      transfers, the limit on the outflow and the gravity work, and the solve
      works in one orthonormal frame per column. The centrifugal force and the
      metric source ``-rho w v / r`` stay outside the solve.

      The solve requires ``type: rk3``, a uniform
      x1 grid with one block in x1, FP64 total-state dynamics or, with ``donor``,
      ``dynamics/perturbation`` in FP32 or FP64 (see below),
      ``ideal-moist`` with species of constant heat capacity only, HLLC,
      reflecting or driver-filled (``custom``) x1 ends, constant gravity as the
      only forcing, and
      ``dynamics/reconstruct/vertical/consistent-temperature: true`` with
      ``consistent-temperature-umin: 0``. ``weno5`` reconstruction,
      ``flux-covariance`` and ``wb-wall-clamp`` on, and periodic or reflecting
      x2 and x3 ends (``custom`` on the cubed sphere, where the panels exchange
      their edges) are required too. Condensates need ``donor``, on either grid.
      They move with the gas: each is one more species of the solve, with gas
      constant 0. The saturation adjustment runs after the solve, as without the
      key. Other curved grids, Coriolis, passive scalars, sedimentation,
      chemistry, diffusion, embedded boundaries, graph capture and CUDA blocks
      are refused, as is every other setting without a test. At driver-filled
      ends the explicit flux is kept and the implicit change sees a wall.

      With ``dynamics/perturbation: true`` the state, primitives and fluxes are
      departures from the reference column, in FP32 with ``precision: float32``.
      The vertical closure forms its total pressure and density in FP64, and the
      column solve is FP64: ``implicit-precision: auto`` means ``float64``. An x1
      face whose density comes out below half of the smaller of its two cells
      takes the mean of the two cells' partial densities, the same weight for
      every species, in FP64. This happens where a contact has left a jump of
      the reference column. ``hydro.icorr.net_flux_face_means`` counts these
      faces by x1 index since the start of the step. The
      horizontal closure and ``phase-precision: float32`` are refused in this
      form. FP32 without ``dynamics/perturbation`` is refused.

      :return: ``"off"`` (default), ``"donor"``, ``"flux-recon"`` or ``"recon"``
      :rtype: str

   .. method:: test_only_closure_off() -> bool
               test_only_closure_off(value: bool) -> ImplicitOptions

      TEST ONLY. Lets ``net_flux`` run without the consistent-temperature
      closure, to measure what the closure costs and does. No deck key sets it.
      Call it before the block is built; the block then prints a ``TEST ONLY``
      line.

      :return: Whether the switch is set (default ``False``)
      :rtype: bool
