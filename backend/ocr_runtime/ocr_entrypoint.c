#define _POSIX_C_SOURCE 200809L

#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

#define MAX_PGM_BYTES 4000128U
#define MAX_AXIS 8192U
#define MAX_PIXELS 4000000U

static void fail(const char *message) {
    fputs(message, stderr);
    fputc('\n', stderr);
    exit(64);
}

static size_t read_all(unsigned char *buffer) {
    size_t used = 0;
    while (used <= MAX_PGM_BYTES) {
        ssize_t count = read(STDIN_FILENO, buffer + used, MAX_PGM_BYTES + 1U - used);
        if (count == 0) {
            return used;
        }
        if (count < 0) {
            if (errno == EINTR) {
                continue;
            }
            fail("OCR input could not be read.");
        }
        used += (size_t)count;
    }
    fail("OCR input exceeds its boundary.");
    return 0;
}

static size_t parse_uint(const unsigned char *buffer, size_t length, size_t *offset) {
    uint64_t value = 0;
    size_t start = *offset;
    while (*offset < length && buffer[*offset] >= '0' && buffer[*offset] <= '9') {
        value = value * 10U + (uint64_t)(buffer[*offset] - '0');
        if (value > UINT32_MAX) {
            fail("OCR input dimensions are invalid.");
        }
        *offset += 1U;
    }
    if (*offset == start) {
        fail("OCR input header is invalid.");
    }
    return (size_t)value;
}

static void validate_canonical_pgm(const unsigned char *buffer, size_t length) {
    size_t offset = 0;
    size_t width;
    size_t height;
    size_t pixels;
    if (length < 12U || buffer[0] != 'P' || buffer[1] != '5' || buffer[2] != '\n') {
        fail("OCR input must be canonical PGM.");
    }
    offset = 3U;
    width = parse_uint(buffer, length, &offset);
    if (offset >= length || buffer[offset++] != ' ') {
        fail("OCR input header is invalid.");
    }
    height = parse_uint(buffer, length, &offset);
    if (offset >= length || buffer[offset++] != '\n') {
        fail("OCR input header is invalid.");
    }
    if (offset + 4U > length || memcmp(buffer + offset, "255\n", 4U) != 0) {
        fail("OCR input depth is invalid.");
    }
    offset += 4U;
    if (width == 0U || height == 0U || width > MAX_AXIS || height > MAX_AXIS) {
        fail("OCR input dimensions exceed their boundary.");
    }
    if (width > MAX_PIXELS / height) {
        fail("OCR input pixel count exceeds its boundary.");
    }
    pixels = width * height;
    if (length - offset != pixels) {
        fail("OCR input payload length is invalid.");
    }
}

static void write_all(int descriptor, const unsigned char *buffer, size_t length) {
    size_t written = 0;
    while (written < length) {
        ssize_t count = write(descriptor, buffer + written, length - written);
        if (count < 0) {
            if (errno == EINTR) {
                continue;
            }
            fail("OCR input could not be forwarded.");
        }
        written += (size_t)count;
    }
}

int main(int argc, char **argv) {
    unsigned char *buffer;
    size_t length;
    int input_pipe[2];
    pid_t child;
    int status;
    char *const command[] = {
        "/usr/local/libexec/tesseract-engine",
        "stdin",
        "stdout",
        "--tessdata-dir",
        "/usr/local/share/tessdata",
        "-l",
        "eng",
        "--oem",
        "1",
        "--psm",
        "3",
        "tsv",
        NULL,
    };

    (void)argv;
    if (argc != 1) {
        fail("OCR worker accepts no arguments.");
    }
    buffer = malloc(MAX_PGM_BYTES + 1U);
    if (buffer == NULL) {
        fail("OCR worker memory allocation failed.");
    }
    length = read_all(buffer);
    validate_canonical_pgm(buffer, length);
    if (pipe(input_pipe) != 0) {
        free(buffer);
        fail("OCR worker pipe creation failed.");
    }
    child = fork();
    if (child < 0) {
        free(buffer);
        fail("OCR worker process creation failed.");
    }
    if (child == 0) {
        close(input_pipe[1]);
        if (dup2(input_pipe[0], STDIN_FILENO) < 0) {
            _exit(70);
        }
        close(input_pipe[0]);
        execv(command[0], command);
        _exit(70);
    }
    close(input_pipe[0]);
    write_all(input_pipe[1], buffer, length);
    memset(buffer, 0, length);
    free(buffer);
    close(input_pipe[1]);
    while (waitpid(child, &status, 0) < 0) {
        if (errno != EINTR) {
            fail("OCR worker process wait failed.");
        }
    }
    if (WIFEXITED(status)) {
        return WEXITSTATUS(status);
    }
    return 70;
}
