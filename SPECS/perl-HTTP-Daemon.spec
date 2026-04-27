# RU: Опциональные тесты (по умолчанию включены, отключать осознанно).
# EN: Optional tests (enabled by default, disable deliberately).
%bcond_with perl_HTTP_Daemon_enables_optional_test

Name:           perl-HTTP-Daemon
Version:        6.16
Release:        1%{?dist}
Summary:        Simple HTTP server class
Summary(ru):    Простой HTTP-сервер на Perl

License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/HTTP-Daemon
Source0:        https://cpan.metacpan.org/authors/id/O/OA/OALDERS/HTTP-Daemon-%{version}.tar.gz

# RU: Используем Makefile.PL без лишних зависимостей (патч из Fedora).
# EN: Use Makefile.PL without extra deps (patch from Fedora).
Patch0:         https://src.fedoraproject.org/rpms/perl-HTTP-Daemon/raw/rawhide/f/HTTP-Daemon-6.04-EU-MM-is-not-deprecated.patch

# RU: Мета-информация НАЙС.ОС (обязательные поля).
# EN: NiceOS metadata (mandatory fields).
Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildArch:      noarch

BuildRequires:  coreutils
BuildRequires:  findutils
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  perl(Carp)
BuildRequires:  perl(Config)
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76
BuildRequires:  perl(File::Spec)
BuildRequires:  perl(File::Temp)
BuildRequires:  perl(HTTP::Date) >= 6
BuildRequires:  perl(HTTP::Request) >= 6
BuildRequires:  perl(HTTP::Response) >= 6
BuildRequires:  perl(HTTP::Status) >= 6
BuildRequires:  perl(IO::Select)
BuildRequires:  perl(IO::Socket::IP) >= 0.32
BuildRequires:  perl(lib)
BuildRequires:  perl(LWP::MediaTypes) >= 6
BuildRequires:  perl(MIME::Base64)
BuildRequires:  perl(Module::Metadata)
BuildRequires:  perl(Socket)
BuildRequires:  perl(strict)
BuildRequires:  perl(Test)
BuildRequires:  perl(Test::More) >= 0.98
BuildRequires:  perl(Test::Needs)
BuildRequires:  perl(URI)
BuildRequires:  perl(warnings)

%if %{with perl_HTTP_Daemon_enables_optional_test}
# RU: Расширенные тесты через LWP — включаются явным флагом сборки.
# EN: Extra tests via LWP — enabled explicitly via build option.
BuildRequires:  perl(LWP::RobotUA)
BuildRequires:  perl(LWP::UserAgent) >= 6.37
%endif

Requires:       perl(HTTP::Date) >= 6
Requires:       perl(HTTP::Request) >= 6
Requires:       perl(HTTP::Response) >= 6
Requires:       perl(HTTP::Status) >= 6
Requires:       perl(IO::Socket::IP) >= 0.32
Requires:       perl(LWP::MediaTypes) >= 6

# RU: Историческая совместимость с libwww-perl.
# EN: Historical compatibility with libwww-perl.
Conflicts:      perl-libwww-perl < 6

# RU: Убираем автосгенерённые “недоспеки” (генератор может добавить без версий).
# EN: Exclude under-specified auto-requires (generator may add them without versions).
%global __requires_exclude %{?__requires_exclude:%{__requires_exclude}|}^perl\\(HTTP::(Date|Request|Response|Status)|IO::Socket::IP|LWP::MediaTypes\\)$

# RU: Убираем приватные тестовые модули из requires/provides.
# EN: Exclude private test modules from requires/provides.
%global __requires_exclude %{?__requires_exclude:%{__requires_exclude}|}^perl\\(TestServer|TestServer::(BasicTests|Reflect)\\)$
%global __provides_exclude %{?__provides_exclude:%{__provides_exclude}|}^perl\\(TestServer|TestServer::(BasicTests|Reflect)\\)$

%description
Instances of the HTTP::Daemon class are HTTP/1.1 servers that listen on a socket
for incoming requests. HTTP::Daemon is a subclass of IO::Socket::IP, so you can
perform socket operations directly on the daemon object.

%description -l ru
Экземпляры HTTP::Daemon — это HTTP/1.1-серверы, которые слушают сокет и
принимают входящие запросы. HTTP::Daemon является подклассом IO::Socket::IP,
поэтому операции с сокетом можно выполнять напрямую на объекте демона.

%package tests
Summary:        Tests for %{name}
Summary(ru):    Тесты для %{name}
BuildArch:      noarch
Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl-Test-Harness
# RU: Генераторы зависимостей могут не увидеть Test::Needs для LWP — фиксируем явно.
# EN: Dependency generators may miss LWP deps via Test::Needs — pin explicitly.
# Requires:       perl(LWP::RobotUA)
# Requires:       perl(LWP::UserAgent) >= 6.37

%description -n %{name}-tests
Tests from %{name}. Execute them with "%{_libexecdir}/%{name}/test".

%description -l ru -n %{name}-tests
Набор тестов из %{name}. Запуск: "%{_libexecdir}/%{name}/test".

%prep
%setup -q -n HTTP-Daemon-%{version}
%patch -P0 -p1

# RU: Помогаем генераторам зависимостей распознать perl-скрипты в тестах (shebang в t/*.t).
# EN: Help dependency generators recognize perl scripts in tests (shebangs in t/*.t).
for F in $(find t/ -name '*.t'); do
    %{__perl} -i -MConfig -ple 'print $Config{startperl} if $. == 1 && !s{\A#!\s*perl}{$Config{startperl}}' "$F"
    %{__chmod} +x "$F"
done

%build
PERL_MM_USE_DEFAULT=1 \
%{__perl} Makefile.PL \
    INSTALLDIRS=vendor \
    NO_PACKLIST=1 \
    NO_PERLLOCAL=1
%make_build

%install
%{__rm} -rf %{buildroot}
%make_install

%perl_process_packlist
%perl_gen_filelist
%{_fixperms} -c %{buildroot}

# RU: Ставим тесты отдельно, чтобы их можно было запускать уже на системе.
# EN: Install tests separately so they can be executed on the target system.
%{__mkdir_p} %{buildroot}%{_libexecdir}/%{name}
%{__cp} -a t %{buildroot}%{_libexecdir}/%{name}
cat > %{buildroot}%{_libexecdir}/%{name}/test << 'EOF'
#!/bin/sh
set -e
cd %{_libexecdir}/%{name} && exec prove -I . -j "$(getconf _NPROCESSORS_ONLN)" -r
EOF
%{__chmod} +x %{buildroot}%{_libexecdir}/%{name}/test

%check
%{__make} test

%files -f %{name}.files
%license LICENCE
%doc Changes CONTRIBUTING README

%files -n %{name}-tests
%{_libexecdir}/%{name}

%changelog
* Mon Jan 19 2026 NiceOS Team <niceos@ncsgp.ru> - 6.16-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
