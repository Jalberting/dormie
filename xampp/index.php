<?php
declare(strict_types=1);
header('X-Content-Type-Options: nosniff');
header('X-Frame-Options: DENY');
header('Referrer-Policy: same-origin');
header("Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'");
$app = __DIR__ . '/index.html';
if (!is_file($app)) {
    http_response_code(503);
    header('Content-Type: text/plain; charset=utf-8');
    echo 'Build the React frontend and copy its dist files here.';
    exit;
}
header('Cache-Control: no-cache');
readfile($app);
