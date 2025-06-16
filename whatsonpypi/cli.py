from __future__ import annotations

import click

from . import __version__
from .toml_parser import add_package_to_pyproject
from .utils import parse_pkg_string, pretty
from .whatsonpypi import run_query


@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(__version__, "-v", "--version")
@click.argument("package")
@click.option(
    "-m",
    "--more",
    is_flag=True,
    required=False,
    default=False,
    show_default=True,
    help="Flag to enable expanded output",
)
@click.option(
    "-d",
    "--docs",
    is_flag=True,
    required=False,
    default=False,
    help="Flag to open docs or homepage of project",
)
@click.option(
    "-o",
    "--open",
    "page",
    is_flag=True,
    required=False,
    default=False,
    help="Flag to open PyPI page",
)
@click.option(
    "-H",
    "--history",
    required=False,
    default=None,
    type=int,
    help="Show release history. Use positive number for most"
    " recent, negative for oldest. E.g. '--history -10' or '--history 10'",
)
@click.option(
    "--add",
    type=click.Path(file_okay=True, dir_okay=False, path_type=str),
    required=False,
    default=None,
    help="Add package to the provided pyproject.toml. Defaults to ./pyproject.toml",
)
@click.option(
    "--optional",
    "optional_group",
    required=False,
    default=None,
    help="Specify optional-dependencies group to add the package under.",
)
@click.option(
    "--dev",
    is_flag=True,
    help="Add to the dev dependency group (e.g. [tool.uv.dependency-groups.dev]).",
)
@click.option(
    "--extra",
    help="Specify extras for the package (e.g. 'security' for requests[security]).",
)
def main(
    package: str,
    more: bool,
    docs: bool,
    page: bool,
    history: int | None,
    add: str | None = None,
    optional_group: str | None = None,
    dev: bool = False,
    extra: str | None = None,
) -> None:
    """
    A CLI tool to get package info from PyPI.

    Example usages:

    $ whatsonpypi django

    OR

    $ wopp django
    """
    try:
        # get version if given
        package_, version, _ = parse_pkg_string(package)
        result = run_query(
            package_ or package,  # parsed package name can be None
            version,
            more,
            docs,
            page,
            history,
        )
        if add:
            # If --add is specified, add the package to pyproject.toml
            add_package_to_pyproject(
                file_path=add,
                package=package_,
                version=version or result.get("current_version"),
                optional_group=optional_group,
            )
            click.echo(f"Package '{package_}' added to {add} successfully.")
            return
        # output is not always expected and might be None sometimes.
        if result:
            pretty(result)

    except Exception as e:
        raise click.ClickException(str(e)) from e


if __name__ == "__main__":
    main()  # pragma: no cover
