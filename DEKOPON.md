# What this branch changes

`dekopon-0.5.0` is RustPython 0.5.0 (tag `0.5.0`, 5a4a7e9b4) with the changes that
[dekopon-provider-python](https://github.com/dekopon-agents/dekopon-provider-python) needs to run it as a WebAssembly
component. They are under RustPython's MIT license (`LICENSE`). `main` is a copy of upstream and has none of them.

An upgrade starts a new branch at the new tag and carries over every change below.

## Two builds give the same bytes

- `crates/derive-impl`: `py_freeze!` encoded its modules in the order of a `HashMap`, and class members and module aliases reached
  generated code in hash order. They use ordered maps and explicit sorts. No module, bytecode or code is dropped or rewritten.
- `crates/vm/build.rs`: `_sysconfigdata` recorded every environment variable of the build, and the crate was stamped with
  `git describe`. The table is empty and the stamps are constant.

## ABC checks without `__subclasses__`

`crates/vm/src/stdlib/_abc.rs`: step 6 of `_abc_subclasscheck` reads the ABC's internal `subclasses` list instead of calling
`cls.__subclasses__()` by attribute. The provider removes `type.__subclasses__` after setup, and every ABC check that missed the
caches then failed (`random.sample`, `collections.Counter`, `statistics.mode`). The list never reaches Python.

## Reference count

`crates/vm/src/object/refcount.rs` replaces `rustpython-common`'s `RefCount` in `object/core.rs`. Upstream leaves 15 bits for the
strong count on wasm32, so the 32,768th reference to one object aborted. This one has 29.

## Running out of memory

Rust aborts when an allocation fails, which the host reports as a trap. `crates/vm/src/memory.rs` explains the checks that raise
`MemoryError` before that. They are called, under `crates/vm/src/`, from:

- `vm/mod.rs` and `frame.rs`: the periodic check in the eval loop and native iteration, `map_slice`, f-strings;
- `sequence.rs`, `sliceable.rs`, `dict_inner.rs`, `protocol/iter.rs`, `utils.rs`: repeat, slice, dict growth, iteration, container
  `repr`;
- `builtins/{bytearray,bytes,int,list,str}.rs`, `bytes_inner.rs`, `byte.rs`, `anystr.rs`: growth, copies, concatenation, `join`,
  splits, `<<` and `**`;
- `stdlib/_io.rs`: in-memory streams.

`builtins/genericalias.rs` only follows a changed signature. `lib.rs` and `object/mod.rs` declare the modules.

Two upstream steps copied a container's contents when memory is shortest, and no longer do:

- `clear` in `builtins/{list,tuple}.rs` hands its buffer over when an object is freed;
- `gc_state.rs` visits children in place (`gc_visit_referents`, also used by `stdlib/gc.rs`) instead of keeping a pointer to each,
  and skips children that cannot be collected. That copy guarded against other threads, so **it has to come back if the
  `threading` feature is ever enabled**.

## Text lengths and whitespace

`crates/common/src/format.rs` applies precision in characters before padding. Cutting at a byte offset inside a character
used to panic. A leading zero fills text on the right by default (`format("abc", "05")` gives `"abc00"`).
Width also counts characters for the `c` format.

`crates/vm/src/builtins/str.rs` counts characters for `str.zfill` before calling the shared helper in `crates/common/src/str.rs`.
Without a separator, `split()` and `rsplit()` recognize every character that passes `isspace()`. Byte strings keep their
own width and whitespace rules.

## Using it from Cargo

Take `rustpython-pylib` from crates.io, not from here. The published package leaves out `Lib/test`, and a build from this
repository would freeze CPython's whole test suite into the program.
