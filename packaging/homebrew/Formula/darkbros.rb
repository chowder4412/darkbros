class Darkbros < Formula
  desc "Terminal chat client for compatible language model providers"
  homepage "https://github.com/chowder4412/darkbros"
  url "https://github.com/chowder4412/darkbros/archive/refs/tags/v0.1.0.tar.gz"
  sha256 "f9489212a47c76600416b533e6cfe88db14ea116175647fec1d314d34ac6b5d5"
  license "LicenseRef-PUOL-1.0"

  depends_on "python@3.12"

  def install
    python = Formula["python@3.12"].opt_bin/"python3.12"
    system python, "-m", "venv", libexec
    system libexec/"bin/python", "-m", "pip", "install", "--upgrade", "pip"
    system libexec/"bin/python", "-m", "pip", "install", buildpath
    bin.install_symlink libexec/"bin/darkbros"
  end

  test do
    assert_match "Darkbros", shell_output("#{bin}/darkbros --help")
  end
end
