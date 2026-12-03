Name:           amneziawg-tools-vds
Version:        3.1.20260812
Release:        1%{?dist}
Summary:        AmneziaWG userspace tools (awg31, awg31-quick)
License:        GPLv2
URL:            https://github.com/vados-dev/amneziawg-tools-vds
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  make
BuildRequires:  gcc
BuildRequires:  systemd
BuildRequires:  systemd-rpm-macros

# coexistence с дистрибутивным AmneziaWG/WireGuard:
# ставим всё в /usr/local (меняются _bindir, _datadir и т.д. каскадно)
%global _prefix /usr/local

# ОТКЛЮЧЕНИЕ DEBUGSOURCE/DEBUGINFO
%global debug_package %{nil}
%global _debugsource_packages %{nil}

%description
Userspace tools for AmneziaWG VPN: awg31 (wireguard-like CLI) and
awg31-quick (script to bring up tunnels). Installed under /usr/local
to coexist with distribution AmneziaWG/WireGuard packages.

%prep
%autosetup -p1

%build
%set_build_flags
%make_build RUNSTATEDIR=%{_rundir} -C src

%install
# PREFIX обязателен: Makefile от него считает BASHCOMPDIR и остальные пути,
# иначе completion уедет в /usr/share при _prefix=/usr/local
%make_install PREFIX=%{_prefix} BINDIR=%{_bindir} MANDIR=%{_mandir} \
    RUNSTATEDIR=%{_rundir} \
    WITH_BASHCOMPLETION=yes WITH_WGQUICK=yes WITH_SYSTEMDUNITS=yes -C src

# --- переименование в awg31* ---
mv %{buildroot}%{_bindir}/awg          %{buildroot}%{_bindir}/awg31
mv %{buildroot}%{_bindir}/awg-quick    %{buildroot}%{_bindir}/awg31-quick
mv %{buildroot}%{_mandir}/man8/awg.8       %{buildroot}%{_mandir}/man8/awg31.8
mv %{buildroot}%{_mandir}/man8/awg-quick.8 %{buildroot}%{_mandir}/man8/awg31-quick.8

cat > %{buildroot}%{_bindir}/awg <<'EOF'
#!/bin/sh
exec /usr/local/bin/awg31 "$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/awg

cat > %{buildroot}%{_bindir}/awg-quick <<'EOF'
#!/bin/sh
exec /usr/local/bin/awg31-quick "$@"
EOF
chmod 0755 %{buildroot}%{_bindir}/awg-quick

# критично: awg-quick дергает 'awg' по имени — прошиваем внутренности,
# иначе awg31-quick упадёт с "command not found"
sed -E -i 's/\bawg(-quick)?\b/awg31\1/g' \
    %{buildroot}%{_bindir}/awg31-quick \
    %{buildroot}%{_mandir}/man8/awg31.8 \
    %{buildroot}%{_mandir}/man8/awg31-quick.8

# completions в /etc/bash_completion.d: оттуда они подхватываются всегда
# с fallback: в зависимости от Makefile файл может лечь в _datadir или /usr/share
mkdir -p %{buildroot}%{_sysconfdir}/bash_completion.d
COMP_AWG=""
COMP_QUICK=""
for d in "%{_datadir}" "/usr/share"; do
    if [ -f "%{buildroot}$d/bash-completion/completions/awg" ]; then
        COMP_AWG="%{buildroot}$d/bash-completion/completions/awg"
    fi
    if [ -f "%{buildroot}$d/bash-completion/completions/awg-quick" ]; then
        COMP_QUICK="%{buildroot}$d/bash-completion/completions/awg-quick"
    fi
done
if [ -n "$COMP_AWG" ]; then
    mv "$COMP_AWG" %{buildroot}%{_sysconfdir}/bash_completion.d/awg31
    sed -E -i 's/\bawg(-quick)?\b/awg31\1/g' \
        %{buildroot}%{_sysconfdir}/bash_completion.d/awg31
fi
if [ -n "$COMP_QUICK" ]; then
    mv "$COMP_QUICK" %{buildroot}%{_sysconfdir}/bash_completion.d/awg31-quick
    sed -E -i 's/\bawg(-quick)?\b/awg31\1/g' \
        %{buildroot}%{_sysconfdir}/bash_completion.d/awg31-quick
fi

# systemd-юниты: переименовать и перепрошить пути под /usr/local
mv %{buildroot}%{_unitdir}/awg-quick@.service %{buildroot}%{_unitdir}/awg31-quick@.service
mv %{buildroot}%{_unitdir}/awg-quick.target   %{buildroot}%{_unitdir}/awg31-quick.target
sed -E -i -e 's|/usr/bin/|/usr/local/bin/|g' \
          -e 's/\bawg(-quick)?\b/awg31\1/g' \
    %{buildroot}%{_unitdir}/awg31-quick@.service \
    %{buildroot}%{_unitdir}/awg31-quick.target

mkdir -p %{buildroot}%{_sysconfdir}/amnezia/amneziawg

%files
%doc README.md
%license COPYING
%{_bindir}/awg31
%{_bindir}/awg31-quick
%{_bindir}/awg
%{_bindir}/awg-quick
%dir %{_sysconfdir}/amnezia/amneziawg
%{_sysconfdir}/bash_completion.d/awg31
%{_sysconfdir}/bash_completion.d/awg31-quick
%{_unitdir}/awg31-quick@.service
%{_unitdir}/awg31-quick.target
%{_mandir}/man8/awg31.8*
%{_mandir}/man8/awg31-quick.8*

%changelog
* Thu Dec 03 2026 local build <local@localhost> - 3.1.20260812-1
- Initial RPM packaging of amneziawg-tools-vds (awg31, awg31-quick)
