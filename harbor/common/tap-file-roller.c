/*
 * Native replacement for the thunar-archive-plugin file-roller.tap wrapper.
 *
 * It has no shell and no execve: it forwards the restricted action, folder and
 * selected file paths over a private Unix socket to the archive dispatcher.
 * The dispatcher runs outside the file-manager Landlock domain and starts a
 * separately-guarded File Roller process (profile "archive-t05") so archive
 * backends (zip/unzip/mv/rm) never become executable from the Thunar process
 * itself, including through Thunar's "Open With" custom-command field.
 * GPL-2.0-or-later.
 */
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>

#define SOCK_PATH "/tmp/.t05_archive.sock"
#define MAX_REQUEST 65536

static int send_field(int fd, const char *value, size_t *total) {
    size_t len = strlen(value) + 1;
    if (*total + len > MAX_REQUEST) return -1;
    *total += len;
    const char *p = value;
    while (len > 0) {
        ssize_t n = send(fd, p, len, MSG_NOSIGNAL);
        if (n < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        if (n == 0) return -1;
        p += (size_t)n;
        len -= (size_t)n;
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: file-roller.tap ACTION FOLDER [FILES...]\n");
        return 2;
    }
    const char *action = argv[1];
    if (strcmp(action, "create") != 0 &&
        strcmp(action, "extract-here") != 0 &&
        strcmp(action, "extract-to") != 0) {
        fprintf(stderr, "Unsupported action '%s'\n", action);
        return 1;
    }

    int fd = socket(AF_UNIX, SOCK_STREAM, 0);
    if (fd < 0) {
        perror("socket");
        return 1;
    }
    struct sockaddr_un addr;
    memset(&addr, 0, sizeof(addr));
    addr.sun_family = AF_UNIX;
    if (strlen(SOCK_PATH) >= sizeof(addr.sun_path)) {
        fprintf(stderr, "socket path too long\n");
        close(fd);
        return 1;
    }
    strcpy(addr.sun_path, SOCK_PATH);
    if (connect(fd, (struct sockaddr *)&addr, sizeof(addr)) < 0) {
        perror("connect archive dispatcher");
        close(fd);
        return 1;
    }

    size_t total = 0;
    int failed = 0;
    failed |= send_field(fd, action, &total);
    failed |= send_field(fd, argv[2], &total);
    for (int i = 3; i < argc && !failed; i++) {
        failed |= send_field(fd, argv[i], &total);
    }
    if (failed) {
        fprintf(stderr, "file-roller.tap: request too large or write failed\n");
        close(fd);
        return 1;
    }
    (void)shutdown(fd, SHUT_WR);

    char response = 0;
    ssize_t n;
    do {
        n = read(fd, &response, 1);
    } while (n < 0 && errno == EINTR);
    close(fd);
    if (n == 1 && response == 'O') return 0;
    fprintf(stderr, "file-roller.tap: archive dispatcher rejected or failed request\n");
    return 1;
}
