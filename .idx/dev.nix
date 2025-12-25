# To learn more about how to use Nix to configure your environment
# see: https://developers.google.com/idx/guides/customize-idx-env
{ pkgs, ... }: {
  # Which nixpkgs channel to use.
  channel = "stable-24.05"; # or "unstable"

  # Use https://search.nixos.org/packages to find packages.
  # Nix lists are space-separated, not comma-separated.
  packages = [
    # Add python with flask and pandas
    (pkgs.python3.withPackages (ps: [
      ps.flask
      ps.pandas
      ps.pytest
      ps.google-generativeai
      ps.requests
      ps.beautifulsoup4
    ]))
  ];

  # Sets environment variables in the workspace
  env = {
    # Replace with your actual Gemini API key
    GEMINI_API_KEY = "YOUR_API_KEY";
  };
  idx = {
    # Search for the extensions you want on https://open-vsx.org/ and use "publisher.id"
    extensions = [
      "ms-python.python"
      "ms-toolsai.jupyter" # Added for better notebook support.
    ];

    # Enable previews
    previews = {
      enable = true;
      previews = {
        web = {
          command = ["python3" "app.py"];
          manager = "web";
        };
      };
    };

    # Workspace lifecycle hooks
    workspace = {
      # Runs when the workspace is (re)started
      onStart = {
        # start-server = "python3 main.py";
      };
    };
  };
}
