{
  inputs.nixpkgs.url = "https://channels.nixos.org/nixpkgs-unstable/nixexprs.tar.zst";

  outputs =
    { self, nixpkgs }:
    let
      pythonLibs = ps: [ ps.jinja2 ];
      site-builder =
        {
          lib,
          python3,
          writers,
        }:
        writers.writePython3Bin "site-builder" {
          libraries = pythonLibs;
        } (builtins.readFile ./build.py);

      website =
        {
          lib,
          stdenv,
          site-builder,
        }:
        stdenv.mkDerivation {
          pname = "beast-site";
          version = "4.1";
          src = lib.fileset.toSource {
            root = ./.;
            fileset = lib.fileset.unions [
              ./data
              ./templates
              ./public
            ];
          };
          nativeBuildInputs = [ site-builder ];
          dontUnpack = true;
          buildPhase = ''
            cp -r $src/. .
            chmod -R u+w .
            site-builder
          '';
          installPhase = ''
            mv out $out
          '';
        };
    in
    {
      packages = builtins.mapAttrs (system: pkgs: {
        site-builder = pkgs.callPackage site-builder { };
        website = pkgs.callPackage website { inherit (self.packages.${system}) site-builder; };
        default = self.packages.${system}.website;
      }) nixpkgs.legacyPackages;

      devShells = builtins.mapAttrs (system: pkgs: {
        default = pkgs.mkShellNoCC {
          inputsFrom = [
            self.packages.${system}.site-builder
            self.packages.${system}.website
          ];
          packages = [
            (pkgs.python3.withPackages pythonLibs)
            pkgs.rsync
            pkgs.imagemagick
            pkgs.ruff
            pkgs.ty
            pkgs.prettier
            pkgs.taplo
            pkgs.nixfmt
            pkgs.nil
            pkgs.typos
            pkgs.typos-lsp
          ];
        };
      }) nixpkgs.legacyPackages;

      formatter = builtins.mapAttrs (
        system: pkgs:
        pkgs.treefmt.withConfig {
          runtimeInputs = [
            pkgs.ruff
            pkgs.prettier
            pkgs.taplo
            pkgs.nixfmt
          ];
          settings = {
            formatter = {
              python = {
                command = "ruff";
                options = [ "format" ];
                includes = [ "*.py" ];
              };
              web = {
                command = "prettier";
                options = [ "--write" ];
                includes = [
                  "*.md"
                  "*.html"
                  "*.css"
                  "*.js"
                ];
              };
              toml = {
                command = "taplo";
                options = [ "format" ];
                includes = [ "*.toml" ];
              };
              nix = {
                command = "nixfmt";
                includes = [ "*.nix" ];
              };
            };
          };
        }
      ) nixpkgs.legacyPackages;
    };
}
