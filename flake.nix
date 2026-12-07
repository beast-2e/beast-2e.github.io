{
  inputs.nixpkgs.url = "https://channels.nixos.org/nixpkgs-unstable/nixexprs.tar.zst";

  outputs =
    { self, nixpkgs }:
    let
      site-builder =
        {
          lib,
          python3,
          rsync,
          git,
          writers,
        }:
        writers.writePython3Bin "site-builder" {
          libraries = ps: [ ps.jinja2 ];
          makeWrapperArgs = [
            "--prefix"
            "PATH"
            ":"
            (lib.makeBinPath [
              rsync
              git
            ])
          ];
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
              ./images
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
        default = pkgs.mkShell {
          inputsFrom = [
            self.packages.${system}.site-builder
            self.packages.${system}.website
          ];
          packages = [
            pkgs.ruff
            pkgs.ty
            pkgs.prettier
            pkgs.taplo
            pkgs.nixfmt
            pkgs.nil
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
