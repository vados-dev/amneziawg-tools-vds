Name:           amneziawg-tools-vds
Version:        1.0.0
Release:        1%{?dist}
Summary:        AmneziaWG userspace tools (awg31, awg31-quick)
License:        GPLv2
URL:            https://github.com/vados-dev/amneziawg-tools-vds
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  gcc make libmnl-devel

%description
Userspace tools for AmneziaWG VPN: awg31 (wireguard-like CLI) and
awg31-quick (script to bring up tunnels).

%prep
%autosetup -n %{name}-%{version}

%build
make -C src

%install
install -D -m 0755 src/wg                    %{buildroot}%{_bindir}/awg31
install -D -m 0755 src/wg-quick/linux.bash   %{buildroot}%{_bindir}/awg31-quick
install -D -m 0644 man/wg.8                  %{buildroot}%{_mandir}/man8/awg31.8
install -D -m 0644 man/wg-quick.8            %{buildroot}%{_mandir}/man8/awg31-quick.8

%files
%{_bindir}/awg31
%{_bindir}/awg31-quick
%{_mandir}/man8/awg31.8*
%{_mandir}/man8/awg31-quick.8*

%changelog
* Thu Dec 03 2026 local build <local@localhost> - 3.1.20260812
- Initial RPM packaging of awg31-tools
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

%global _prefix /usr/local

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
%make_install BINDIR=%{_bindir} MANDIR=%{_mandir} RUNSTATEDIR=%{_rundir} \
WITH_BASHCOMPLETION=yes WITH_WGQUICK=yes WITH_SYSTEMDUNITS=yes -C src

# --- переименование в awg31* ---
mv %{buildroot}%{_bindir}/awg          %{buildroot}%{_bindir}/awg31
mv %{buildroot}%{_bindir}/awg-quick    %{buildroot}%{_bindir}/awg31-quick
mv %{buildroot}%{_mandir}/man8/awg.8       %{buildroot}%{_mandir}/man8/awg31.8
mv %{buildroot}%{_mandir}/man8/awg-quick.8 %{buildroot}%{_mandir}/man8/awg31-quick.8

# критично: awg-quick дергает 'awg' по имени — прошиваем внутренности,
# иначе awg31-quick упадёт с "command not found"
sed -E -i 's/\bawg(-quick)?\b/awg31\1/g' \
    %{buildroot}%{_bindir}/awg31-quick \
    %{buildroot}%{_mandir}/man8/awg31.8 \
    %{buildroot}%{_mandir}/man8/awg31-quick.8

# completions в /etc/bash_completion.d: оттуда они подхватываются всегда
mkdir -p %{buildroot}%{_sysconfdir}/bash_completion.d
mv %{buildroot}%{_datadir}/bash-completion/completions/awg \
   %{buildroot}%{_sysconfdir}/bash_completion.d/awg31
mv %{buildroot}%{_datadir}/bash-completion/completions/awg-quick \
   %{buildroot}%{_sysconfdir}/bash_completion.d/awg31-quick
sed -E -i 's/\bawg(-quick)?\b/awg31\1/g' \
    %{buildroot}%{_sysconfdir}/bash_completion.d/awg31 \
    %{buildroot}%{_sysconfdir}/bash_completion.d/awg31-quick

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
%dir %{_sysconfdir}/amnezia/amneziawg
%{_sysconfdir}/bash_completion.d/awg31
%{_sysconfdir}/bash_completion.d/awg31-quick
%{_unitdir}/awg31-quick@.service
%{_unitdir}/awg31-quick.target
%{_mandir}/man8/awg31.8*
%{_mandir}/man8/awg31-quick.8*

%changelog
* Thu Dec 03 2026 local build <local@localhost> - 3.1.20260812-1
- Initial RPM packaging of awg31-tools (based on upstream spec)
