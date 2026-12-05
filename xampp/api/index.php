<?php
declare(strict_types=1);

/* Dormie JSON API for XAMPP Apache + MariaDB/MySQL. */
date_default_timezone_set('UTC');
$configFile = dirname(__DIR__) . '/config.php';
if (!is_file($configFile)) {
    http_response_code(503);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode(['detail' => 'Copy config.example.php to config.php and configure the database connection.']);
    exit;
}
$config = require $configFile;
$secureCookie = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off');
session_name('dormie_session');
session_set_cookie_params([
    'lifetime' => 86400, 'path' => '/', 'secure' => $secureCookie,
    'httponly' => true, 'samesite' => 'Strict',
]);
session_start();

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('X-Frame-Options: DENY');
header('Referrer-Policy: same-origin');
header("Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'");
header('Cache-Control: no-store');

final class ApiError extends RuntimeException {
    public int $status;
    public function __construct(string $message, int $status = 400) { parent::__construct($message); $this->status = $status; }
}

function sendJson($value, int $status = 200): never {
    $pdo = $GLOBALS['pdoConnection'] ?? null;
    if ($pdo instanceof PDO && $pdo->inTransaction()) {
        if ($status < 400) $pdo->commit(); else $pdo->rollBack();
    }
    http_response_code($status);
    echo json_encode($value, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE);
    exit;
}
function fail(string $message, int $status = 400): never { throw new ApiError($message, $status); }
function db(): PDO {
    global $config;
    global $pdoConnection;
    if (!isset($pdoConnection)) $pdoConnection = null;
    $pdo = $pdoConnection;
    if ($pdo === null) {
        $pdo = new PDO($config['dsn'], $config['username'], $config['password'], [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => false,
        ]);
        $pdo->exec("SET time_zone = '+00:00'");
        $pdoConnection = $pdo;
    }
    return $pdo;
}
function query(string $sql, array $params = []): PDOStatement {
    $stmt = db()->prepare($sql); $stmt->execute($params); return $stmt;
}
function rows(string $sql, array $params = []): array { return query($sql, $params)->fetchAll(); }
function row(string $sql, array $params = []): ?array { $v = query($sql, $params)->fetch(); return $v === false ? null : $v; }
function jsonBody(): array {
    $raw = file_get_contents('php://input');
    $data = json_decode($raw ?: '', true);
    if (!is_array($data)) fail('Request body must be a JSON object.', 422);
    return $data;
}
function strField(array $data, string $key, int $min, int $max, bool $trim = true): string {
    $v = $data[$key] ?? null;
    if (!is_string($v)) fail("$key must be text.", 422);
    if ($trim) $v = trim($v);
    if (mbLength($v) < $min || mbLength($v) > $max) fail("$key must be between $min and $max characters.", 422);
    return $v;
}
function mbLength(string $s): int { return function_exists('mb_strlen') ? mb_strlen($s, 'UTF-8') : strlen($s); }
function intField(array $data, string $key, int $min, int $max): int {
    $v = $data[$key] ?? null;
    if (!is_int($v) || $v < $min || $v > $max) fail("$key must be an integer from $min to $max.", 422);
    return $v;
}
function boolField(array $data, string $key, bool $default = false): bool {
    $v = $data[$key] ?? $default;
    if (!is_bool($v)) fail("$key must be true or false.", 422);
    return $v;
}
function dateField(array $data, string $key): string {
    $v = $data[$key] ?? null;
    if (!is_string($v) || !preg_match('/^\d{4}-\d{2}-\d{2}$/', $v)) fail("$key must be a date in YYYY-MM-DD format.", 422);
    $d = DateTimeImmutable::createFromFormat('!Y-m-d', $v);
    if (!$d || $d->format('Y-m-d') !== $v) fail("$key is not a valid date.", 422);
    return $v;
}
function utcNow(): string { return (new DateTimeImmutable('now', new DateTimeZone('UTC')))->format('Y-m-d H:i:s.u'); }
function isoUtc(?string $v): ?string {
    if ($v === null) return null;
    return (new DateTimeImmutable($v, new DateTimeZone('UTC')))->format('Y-m-d\TH:i:s.u\Z');
}
function todayManila(): string { return (new DateTimeImmutable('now', new DateTimeZone('Asia/Manila')))->format('Y-m-d'); }
function mondayOf(string $date): string {
    $d = new DateTimeImmutable($date); return $d->modify('monday this week')->format('Y-m-d');
}
function validateWeek(string $date): string {
    if ((int)(new DateTimeImmutable($date))->format('N') !== 1) fail('Choose a Monday; each week ends on the following Sunday.', 422);
    return (new DateTimeImmutable($date))->modify('+6 days')->format('Y-m-d');
}
function startedBefore(?string $joined, string $due): bool {
    if (!$joined) return false;
    $local = (new DateTimeImmutable($joined, new DateTimeZone('UTC')))->setTimezone(new DateTimeZone('Asia/Manila'))->format('Y-m-d');
    return $local <= $due;
}
function lockWrites(): void {
    $pdo = db();
    if (!$pdo->inTransaction()) $pdo->beginTransaction();
    query('SELECT id FROM app_write_lock WHERE id=1 FOR UPDATE');
}
function rollbackIfActive(): void {
    $pdo = $GLOBALS['pdoConnection'] ?? null;
    if ($pdo instanceof PDO && $pdo->inTransaction()) $pdo->rollBack();
}
function currentUser(bool $write = false): array {
    $id = (int)($_SESSION['resident_id'] ?? 0);
    $resident = $id ? row('SELECT * FROM resident WHERE resident_id=? AND is_active=1', [$id]) : null;
    if (!$resident) fail('Please log in to continue.', 401);
    if ($write) {
        $expected = (string)($_SESSION['csrf'] ?? '');
        $actual = (string)($_SERVER['HTTP_X_CSRF_TOKEN'] ?? '');
        if ($expected === '' || !hash_equals($expected, $actual)) fail('Session security token missing. Reload and try again.', 403);
        lockWrites();
    }
    return $resident;
}
function establishSession(array $r): void {
    session_regenerate_id(true);
    $_SESSION = ['resident_id' => (int)$r['resident_id'], 'csrf' => rtrim(strtr(base64_encode(random_bytes(32)), '+/', '-_'), '=')];
}
function activeResidents(): array { return rows('SELECT resident_id,name,username,joined_at FROM resident WHERE is_active=1 ORDER BY resident_id'); }
function mustRow(string $table, string $idColumn, int $id): array {
    $r = row("SELECT * FROM `$table` WHERE `$idColumn`=?", [$id]);
    if (!$r) fail('Record not found.', 404); return $r;
}
function meansByChore(): array {
    $out = [];
    foreach (rows('SELECT cr.chore_id,AVG(cr.intensity_rating) AS mean,COUNT(*) AS rating_count FROM chore_rating cr JOIN resident r ON r.resident_id=cr.resident_id WHERE r.is_active=1 GROUP BY cr.chore_id') as $r) $out[(int)$r['chore_id']] = [(float)$r['mean'], (int)$r['rating_count']];
    return $out;
}
function liveDelegation(int $aid): ?array { return row("SELECT * FROM delegation WHERE assignment_id=? AND status IN ('pending','accepted') LIMIT 1", [$aid]); }
function responsibleId(array $a): int {
    $d = liveDelegation((int)$a['assignment_id']);
    return $d && $d['status'] === 'accepted' ? (int)$d['substitute_resident_id'] : (int)$a['resident_id'];
}
function eligibleSubstitutes(array $a): array {
    return rows('SELECT r.resident_id,r.name FROM resident r JOIN availability av ON av.resident_id=r.resident_id AND av.weekday=? AND av.is_available=1 WHERE r.is_active=1 AND r.resident_id<>? ORDER BY r.resident_id', [(int)(new DateTimeImmutable($a['due_date']))->format('N'), (int)$a['resident_id']]);
}
function assignmentData(int $aid): array {
    $a = mustRow('assignment', 'assignment_id', $aid);
    $c = mustRow('chore', 'chore_id', (int)$a['chore_id']);
    $original = mustRow('resident', 'resident_id', (int)$a['resident_id']);
    $responsible = responsibleId($a);
    $resp = mustRow('resident', 'resident_id', $responsible);
    $d = liveDelegation($aid);
    return [
        'assignment_id'=>(int)$a['assignment_id'], 'chore_id'=>(int)$c['chore_id'], 'name'=>$c['name'], 'description'=>$c['description'],
        'resident_id'=>(int)$a['resident_id'], 'original_name'=>$original['name'], 'responsible_id'=>$responsible, 'responsible_name'=>$resp['name'],
        'due_date'=>$a['due_date'], 'workload_points'=>(float)$a['workload_points'], 'status'=>$a['status'], 'completed_at'=>isoUtc($a['completed_at']),
        'rationale'=>json_decode($a['rationale'], true), 'delegation_status'=>$d['status'] ?? null,
    ];
}
function reportRows(): array {
    return rows("SELECT a.*,w.start_date,w.end_date,COALESCE(d.substitute_resident_id,a.resident_id) AS responsible_id FROM assignment a JOIN `week` w ON w.week_id=a.week_id LEFT JOIN delegation d ON d.assignment_id=a.assignment_id AND d.status='accepted'");
}
function totalsFor(array $items, int $rid, ?array $starts = null): array {
    $t=['original'=>0.0,'actual'=>0.0,'completed'=>0.0];
    foreach ($items as $a) {
        if ($starts !== null && !in_array($a['start_date'], $starts, true)) continue;
        if ((int)$a['resident_id'] === $rid) $t['original'] += (float)$a['workload_points'];
        if ((int)$a['responsible_id'] === $rid) {
            $t['actual'] += (float)$a['workload_points'];
            if ($a['status'] === 'completed') $t['completed'] += (float)$a['workload_points'];
        }
    }
    return $t;
}
function historyStarts(string $start): array {
    $boundary = min($start, mondayOf(todayManila())); $out=[];
    for ($i=1;$i<=4;$i++) $out[]=(new DateTimeImmutable($boundary))->modify("-$i week")->format('Y-m-d');
    return $out;
}
function statisticsFor(string $start): array {
    validateWeek($start); $items=reportRows(); $weeks=rows('SELECT start_date,end_date FROM `week`'); $prev=historyStarts($start); $out=[];
    foreach (activeResidents() as $r) {
        $eligible=[];
        foreach ($weeks as $w) if (startedBefore($r['joined_at'],$w['end_date'])) $eligible[]=$w['start_date'];
        $all=totalsFor($items,(int)$r['resident_id']); $elig=totalsFor($items,(int)$r['resident_id'],$eligible); $avg=[];
        foreach ($elig as $k=>$v) $avg[$k]=count($eligible) ? $v/count($eligible) : null;
        $weekly=totalsFor($items,(int)$r['resident_id'],[$start]); $own=[];
        foreach ($items as $a) if ($a['start_date']===$start && (int)$a['responsible_id']===(int)$r['resident_id']) $own[]=$a;
        $out[]=['resident_id'=>(int)$r['resident_id'],'name'=>$r['name'],'weekly'=>$weekly,'four_week'=>totalsFor($items,(int)$r['resident_id'],$prev),'cumulative'=>$all,'average'=>$avg,'eligible_weeks'=>count($eligible),'count'=>count($own),'completed_count'=>count(array_filter($own,fn($a)=>$a['status']==='completed'))];
    }
    return $out;
}
function generation(string $start): array {
    $end=validateWeek($start); $chores=rows('SELECT * FROM chore WHERE is_active=1'); $means=meansByChore(); $unrated=[];
    foreach ($chores as $c) if (!isset($means[(int)$c['chore_id']])) $unrated[]=$c['name'];
    if ($unrated) fail('Generation blocked. Rate these unrated chores first: '.implode(', ',$unrated),422);
    $week=row('SELECT * FROM `week` WHERE start_date=?',[$start]);
    if (!$week) { query('INSERT INTO `week` (start_date,end_date) VALUES (?,?)',[$start,$end]); $week=['week_id'=>(int)db()->lastInsertId(),'start_date'=>$start,'end_date'=>$end]; }
    $residents=activeResidents(); $items=reportRows(); $prev=historyStarts($start); $hist=[];$planned=[];$counts=[];
    foreach ($residents as $r) {
        $eligible=[]; foreach ($prev as $s) if (startedBefore($r['joined_at'],(new DateTimeImmutable($s))->modify('+6 days')->format('Y-m-d'))) $eligible[]=$s;
        $hist[(int)$r['resident_id']]=count($eligible)?totalsFor($items,(int)$r['resident_id'],$eligible)['actual']/count($eligible):0.0;
        $planned[(int)$r['resident_id']]=totalsFor($items,(int)$r['resident_id'],[$start])['actual']; $counts[(int)$r['resident_id']]=0;
        foreach ($items as $it) if ($it['start_date']===$start && (int)$it['responsible_id']===(int)$r['resident_id']) $counts[(int)$r['resident_id']]++;
    }
    $availability=[]; foreach (rows('SELECT resident_id,weekday FROM availability WHERE is_available=1') as $a) $availability[(int)$a['resident_id'].':'.(int)$a['weekday']]=true;
    $existing=[]; foreach ($items as $it) if ($it['start_date']===$start) $existing[(int)$it['chore_id']]=true;
    usort($chores,fn($a,$b)=>($means[(int)$b['chore_id']][0]<=>$means[(int)$a['chore_id']][0]) ?: ((int)$a['chore_id']<=>(int)$b['chore_id']));
    $warnings=[];$created=[];
    foreach ($chores as $c) {
        $cid=(int)$c['chore_id']; if (isset($existing[$cid])) continue;
        $due=(new DateTimeImmutable($start))->modify('+'.((int)$c['due_weekday']-1).' days')->format('Y-m-d'); $eligible=[];
        foreach ($residents as $r) if (isset($availability[(int)$r['resident_id'].':'.(int)$c['due_weekday']]) && startedBefore($r['joined_at'],$due)) $eligible[]=$r;
        if (!$eligible) { $warnings[]=$c['name'].': no eligible resident on '.(new DateTimeImmutable($due))->format('l').'; remains unassigned.'; continue; }
        $key=fn($r)=>[$hist[(int)$r['resident_id']]+$planned[(int)$r['resident_id']],$counts[(int)$r['resident_id']],(int)$r['resident_id']];
        usort($eligible,fn($a,$b)=>$key($a)<=>$key($b)); $winner=$eligible[0]; $rid=(int)$winner['resident_id']; $candidates=[];
        foreach ($eligible as $r) $candidates[]=['resident_id'=>(int)$r['resident_id'],'burden'=>$key($r)[0],'current_chores'=>$counts[(int)$r['resident_id']]];
        $rationale=['score'=>$means[$cid][0],'rating_count'=>$means[$cid][1],'available_weekday'=>(int)$c['due_weekday'],'historical_average'=>$hist[$rid],'planned_before'=>$planned[$rid],'adjusted_burden'=>$key($winner)[0],'history_weeks'=>$prev,'candidates'=>$candidates,'basis'=>'Lowest historical average + planned points; ties use fewest current-week chores, then ascending resident ID.'];
        query('INSERT INTO assignment (resident_id,chore_id,week_id,due_date,workload_points,status,completed_at,rationale) VALUES (?,?,?,?,?,\'pending\',NULL,?)',[$rid,$cid,(int)$week['week_id'],$due,$means[$cid][0],json_encode($rationale)]);
        $created[]=(int)db()->lastInsertId(); $planned[$rid]+=$means[$cid][0];$counts[$rid]++;
    }
    return ['created'=>$created,'existing_count'=>count($existing),'warnings'=>$warnings,'week_id'=>(int)$week['week_id']];
}

try {
    $method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
    $uri = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';
    $apiPosition = strpos($uri, '/api');
    $path = $apiPosition === false ? '/' : (substr($uri, $apiPosition + 4) ?: '/');
    if ($method === 'OPTIONS') sendJson(['ok'=>true]);
    if ($method !== 'GET' && $method !== 'HEAD') {
        $origin=$_SERVER['HTTP_ORIGIN']??''; $host=$_SERVER['HTTP_HOST']??'';
        if ($origin && parse_url($origin,PHP_URL_HOST) && strtolower(parse_url($origin,PHP_URL_HOST)) !== strtolower(explode(':',$host)[0])) fail('Cross-origin requests are not permitted.',403);
        if (!preg_match('#/(complete|logout)$#',$path) && stripos($_SERVER['CONTENT_TYPE']??'','application/json')===false) fail('Use application/json.',415);
    }
    $body = in_array($method,['POST','PUT','PATCH'],true) && !preg_match('#/(complete|logout)$#',$path) ? jsonBody() : [];

    if ($method==='GET' && $path==='/health') sendJson(['status'=>'ok']);
    if ($method==='GET' && $path==='/auth/residents') {
        sendJson(array_map(fn($r)=>['resident_id'=>(int)$r['resident_id'],'name'=>$r['name'],'username'=>$r['username']],activeResidents()));
    }
    if ($method==='POST' && $path==='/auth/signup') {
        $name=strField($body,'name',1,100); $username=strField($body,'username',3,40);
        if (!preg_match('/^[a-zA-Z0-9_]{3,40}$/',$username)) fail('username must use 3-40 letters, numbers, or underscores.',422);
        $password=strField($body,'password',8,128,false); lockWrites();
        if (row('SELECT resident_id FROM resident WHERE username=?', [strtolower($username)])) fail('This username is already taken.',409);
        if (!defined('PASSWORD_ARGON2ID')) fail('This PHP build needs Argon2id support to verify Dormie resident passwords.',503);
        $hash=password_hash($password,PASSWORD_ARGON2ID);
        if (!$hash) fail('PHP Argon2id support is required to create resident passwords.',503);
        query('INSERT INTO resident (name,username,password_hash,is_active,joined_at) VALUES (?,?,?,1,?)',[$name,strtolower($username),$hash,utcNow()]);
        $r=mustRow('resident','resident_id',(int)db()->lastInsertId()); establishSession($r);
        sendJson(meData($r));
    }
    if ($method==='POST' && $path==='/auth/login') {
        $username=strField($body,'username',3,40); $password=strField($body,'password',8,128,false);
        $r=row('SELECT * FROM resident WHERE username=?',[strtolower($username)]);
        if ($r && str_starts_with($r['password_hash'], '$argon2id$') && (!function_exists('password_algos') || !in_array('argon2id', password_algos(), true))) fail('This PHP build needs Argon2id support to verify Dormie resident passwords.',503);
        if (!$r || !(int)$r['is_active'] || !password_verify($password,$r['password_hash'])) fail('Invalid username or password.',401);
        establishSession($r); sendJson(meData($r));
    }
    if ($method==='GET' && $path==='/me') {
        $r=currentUser(); sendJson(meData($r)+['csrf'=>$_SESSION['csrf'],'today'=>todayManila(),'current_week'=>mondayOf(todayManila())]);
    }
    if ($method==='POST' && $path==='/auth/logout') {
        $r=currentUser(true); $_SESSION=[]; session_regenerate_id(true); sendJson(['message'=>'Logged out.']);
    }
    if ($method==='PATCH' && $path==='/me') {
        $r=currentUser(true); $name=strField($body,'name',1,100); query('UPDATE resident SET name=? WHERE resident_id=?',[$name,(int)$r['resident_id']]); sendJson(meData(mustRow('resident','resident_id',(int)$r['resident_id'])));
    }
    if ($method==='GET' && $path==='/residents') { currentUser(); sendJson(array_map(fn($r)=>['resident_id'=>(int)$r['resident_id'],'name'=>$r['name']],activeResidents())); }
    if (preg_match('#^/residents/(\d+)/status$#',$path,$m) && $method==='GET') {
        currentUser(); $rid=(int)$m[1]; $start=$_GET['start']??''; if (!is_string($start)) fail('start is required.',422); dateField(['start'=>$start],'start');
        $viewed=mustRow('resident','resident_id',$rid); if (!(int)$viewed['is_active']) fail('Resident is inactive.',404);
        $stats=statisticsFor($start); $result=null; foreach($stats as $x) if ($x['resident_id']===$rid) $result=$x;
        $tasks=rows('SELECT a.assignment_id FROM assignment a JOIN `week` w ON w.week_id=a.week_id WHERE w.start_date=? ORDER BY a.due_date,a.assignment_id',[$start]);
        $assignments=[]; foreach($tasks as $a){$d=assignmentData((int)$a['assignment_id']);if($d['responsible_id']===$rid||$d['resident_id']===$rid)$assignments[]=$d;}
        sendJson($result+['joined_at'=>isoUtc($viewed['joined_at']),'assignments'=>$assignments]);
    }
    if ($method==='GET' && $path==='/availability') {
        $r=currentUser(); $saved=[]; foreach(rows('SELECT weekday,is_available FROM availability WHERE resident_id=?',[(int)$r['resident_id']]) as $a)$saved[(int)$a['weekday']]=(bool)$a['is_available'];
        $days=[]; for($i=1;$i<=7;$i++)$days[]=$saved[$i]??false; sendJson(['days'=>$days]);
    }
    if ($method==='PUT' && $path==='/availability') {
        $r=currentUser(true); $days=$body['days']??null;if(!is_array($days)||count($days)!==7)fail('days must contain seven boolean values.',422);foreach($days as $v)if(!is_bool($v))fail('days must contain seven boolean values.',422);
        for($i=1;$i<=7;$i++)query('INSERT INTO availability (resident_id,weekday,is_available) VALUES (?,?,?) ON DUPLICATE KEY UPDATE is_available=VALUES(is_available)',[(int)$r['resident_id'],$i,$days[$i-1]?1:0]);sendJson(['days'=>$days]);
    }
    if ($method==='GET' && $path==='/chores') {
        $r=currentUser();$means=meansByChore();$own=[];foreach(rows('SELECT chore_id,intensity_rating FROM chore_rating WHERE resident_id=?',[(int)$r['resident_id']])as$x)$own[(int)$x['chore_id']]=(int)$x['intensity_rating'];$out=[];
        foreach(rows('SELECT * FROM chore ORDER BY chore_id')as$c){$id=(int)$c['chore_id'];$out[]=['chore_id'=>$id,'name'=>$c['name'],'description'=>$c['description'],'due_weekday'=>(int)$c['due_weekday'],'frequency'=>$c['frequency'],'is_active'=>(bool)$c['is_active'],'mean'=>$means[$id][0]??null,'rating_count'=>$means[$id][1]??0,'my_rating'=>$own[$id]??null];}sendJson($out);
    }
    if ($method==='POST' && $path==='/chores') {
        currentUser(true);$name=strField($body,'name',1,100);$desc=strField($body,'description',0,2000);$day=intField($body,'due_weekday',1,7);$active=boolField($body,'is_active',true);
        query("INSERT INTO chore(name,description,frequency,due_weekday,is_active) VALUES(?,?,'weekly',?,?)",[$name,$desc,$day,$active?1:0]);sendJson(['chore_id'=>(int)db()->lastInsertId()]);
    }
    if (preg_match('#^/chores/(\d+)$#',$path,$m) && $method==='PUT') {
        currentUser(true);$id=(int)$m[1];$c=mustRow('chore','chore_id',$id);$name=strField($body,'name',1,100);$desc=strField($body,'description',0,2000);$day=intField($body,'due_weekday',1,7);$active=boolField($body,'is_active',true);
        if((int)$c['due_weekday']!==$day && row('SELECT assignment_id FROM assignment WHERE chore_id=? LIMIT 1',[$id]))fail('This chore has assignment history. Retire it and create a new chore to change its due weekday.',409);
        query('UPDATE chore SET name=?,description=?,frequency=\'weekly\',due_weekday=?,is_active=? WHERE chore_id=?',[$name,$desc,$day,$active?1:0,$id]);sendJson(['chore_id'=>$id]);
    }
    if (preg_match('#^/chores/(\d+)/rating$#',$path,$m) && $method==='PUT') {
        $r=currentUser(true);$id=(int)$m[1];$c=mustRow('chore','chore_id',$id);if(!(int)$c['is_active'])fail('Retired chores cannot receive new or updated ratings.',409);$rating=intField($body,'intensity_rating',1,5);
        query('INSERT INTO chore_rating(resident_id,chore_id,intensity_rating,rated_at) VALUES(?,?,?,?) ON DUPLICATE KEY UPDATE intensity_rating=VALUES(intensity_rating),rated_at=VALUES(rated_at)',[(int)$r['resident_id'],$id,$rating,utcNow()]);sendJson(['intensity_rating'=>$rating]);
    }
    if ($method==='GET' && $path==='/weeks') {currentUser();sendJson(rows('SELECT week_id,start_date,end_date FROM `week` ORDER BY start_date DESC'));}
    if ($method==='POST' && $path==='/weeks/generate') {
        currentUser(true);$start=dateField($body,'start_date');if($start<mondayOf(todayManila()))fail('Generate the current or an upcoming week. Past weeks are read-only for generation.',422);sendJson(generation($start));
    }
    if ($method==='GET' && $path==='/assignments') {
        currentUser();$start=$_GET['start']??'';dateField(['start'=>$start],'start');validateWeek($start);$out=[];foreach(rows('SELECT a.assignment_id FROM assignment a JOIN `week` w ON w.week_id=a.week_id WHERE w.start_date=? ORDER BY a.due_date,a.assignment_id',[$start])as$a)$out[]=assignmentData((int)$a['assignment_id']);sendJson($out);
    }
    if (preg_match('#^/assignments/(\d+)$#',$path,$m) && $method==='GET') {currentUser();sendJson(assignmentData((int)$m[1]));}
    if (preg_match('#^/assignments/(\d+)/complete$#',$path,$m) && $method==='POST') {
        $r=currentUser(true);$id=(int)$m[1];$a=mustRow('assignment','assignment_id',$id);if(responsibleId($a)!==(int)$r['resident_id'])fail('Only the currently responsible resident may complete this chore.',403);if($a['status']==='completed')fail('This chore is already completed.',409);$d=liveDelegation($id);if($d&&$d['status']==='pending')query("UPDATE delegation SET status='cancelled' WHERE delegation_id=?",[(int)$d['delegation_id']]);query("UPDATE assignment SET status='completed',completed_at=? WHERE assignment_id=?",[utcNow(),$id]);sendJson(assignmentData($id));
    }
    if (preg_match('#^/assignments/(\d+)/substitutes$#',$path,$m) && $method==='GET') {
        $r=currentUser();$a=mustRow('assignment','assignment_id',(int)$m[1]);if((int)$a['resident_id']!==(int)$r['resident_id'])fail('Only the original assignee may review substitutes.',403);$week=mustRow('week','week_id',(int)$a['week_id']);$stats=statisticsFor($week['start_date']);$points=[];foreach($stats as $s)$points[(int)$s['resident_id']]=$s['weekly']['actual'];$out=[];foreach(eligibleSubstitutes($a)as$x)$out[]=['resident_id'=>(int)$x['resident_id'],'name'=>$x['name'],'points'=>$points[(int)$x['resident_id']]??0];sendJson($out);
    }
    if (preg_match('#^/assignments/(\d+)/delegations$#',$path,$m) && $method==='POST') {
        $r=currentUser(true);$aid=(int)$m[1];$a=mustRow('assignment','assignment_id',$aid);$sub=intField($body,'substitute_resident_id',1,PHP_INT_MAX);$reason=strField($body,'reason',1,1000);
        if((int)$a['resident_id']!==(int)$r['resident_id'])fail('Only the original assignee can request a substitute.',403);if($a['status']==='completed'||liveDelegation($aid))fail('This assignment is completed or already has an active request.',409);$eligible=array_column(eligibleSubstitutes($a),'resident_id');if(!in_array((string)$sub,$eligible,true)&&!in_array($sub,$eligible,true))fail('Substitute must be another active resident available on the due weekday.',422);
        query("INSERT INTO delegation(assignment_id,substitute_resident_id,reason,delegated_at,status) VALUES(?,?,?,?,'pending')",[$aid,$sub,$reason,utcNow()]);sendJson(['delegation_id'=>(int)db()->lastInsertId(),'status'=>'pending']);
    }
    if ($method==='GET' && $path==='/delegations') {
        $r=currentUser();$data=rows('SELECT d.*,a.assignment_id,a.resident_id,a.chore_id,a.due_date,a.workload_points,c.name,r.name AS original_name,s.name AS substitute_name FROM delegation d JOIN assignment a ON a.assignment_id=d.assignment_id JOIN chore c ON c.chore_id=a.chore_id JOIN resident r ON r.resident_id=a.resident_id JOIN resident s ON s.resident_id=d.substitute_resident_id WHERE d.substitute_resident_id=? OR a.resident_id=? ORDER BY d.delegation_id DESC',[(int)$r['resident_id'],(int)$r['resident_id']]);$out=[];foreach($data as $d)$out[]=['delegation_id'=>(int)$d['delegation_id'],'assignment_id'=>(int)$d['assignment_id'],'name'=>$d['name'],'original_name'=>$d['original_name'],'substitute_name'=>$d['substitute_name'],'resident_id'=>(int)$d['resident_id'],'substitute_resident_id'=>(int)$d['substitute_resident_id'],'reason'=>$d['reason'],'status'=>$d['status'],'due_date'=>$d['due_date'],'workload_points'=>(float)$d['workload_points'],'delegated_at'=>isoUtc($d['delegated_at'])];sendJson($out);
    }
    if (preg_match('#^/delegations/(\d+)$#',$path,$m) && $method==='PATCH') {
        $r=currentUser(true);$id=(int)$m[1];$d=mustRow('delegation','delegation_id',$id);$action=$body['status']??'';if(!in_array($action,['accepted','rejected','cancelled'],true))fail('status must be accepted, rejected, or cancelled.',422);$a=mustRow('assignment','assignment_id',(int)$d['assignment_id']);$expected=$action==='cancelled'?(int)$a['resident_id']:(int)$d['substitute_resident_id'];if((int)$r['resident_id']!==$expected)fail('You cannot respond to this request.',403);if($d['status']!=='pending'||$a['status']==='completed')fail('This request is no longer pending. Refresh to see its current state.',409);if($action==='accepted'){$ids=array_map('intval',array_column(eligibleSubstitutes($a),'resident_id'));if(!in_array((int)$r['resident_id'],$ids,true))fail('You are no longer eligible on the due weekday. Update availability or reject.',409);}query('UPDATE delegation SET status=? WHERE delegation_id=?',[$action,$id]);sendJson(['status'=>$action]);
    }
    if ($method==='GET' && $path==='/statistics') {currentUser();$start=$_GET['start']??'';dateField(['start'=>$start],'start');sendJson(statisticsFor($start));}

    fail('Not found.',404);
} catch (ApiError $e) {
    rollbackIfActive();
    sendJson(['detail'=>$e->getMessage()],$e->status);
} catch (PDOException $e) {
    rollbackIfActive();
    $info=$e->errorInfo??[]; $code=(int)($info[1]??0);
    if ($code===1062) sendJson(['detail'=>'This change conflicts with an existing record. Refresh and retry.'],409);
    if (in_array($code,[1644,3819],true)) sendJson(['detail'=>'This change violates a database constraint.'],409);
    error_log('Dormie database error: '.$e->getMessage());
    sendJson(['detail'=>'Database unavailable. Check the XAMPP database connection and retry.'],503);
} catch (Throwable $e) {
    rollbackIfActive();
    error_log('Dormie API error: '.$e->getMessage());
    sendJson(['detail'=>'Dormie could not complete the request. Try again.'],500);
}

function meData(array $r): array {
    $availability=(int)(row('SELECT COUNT(*) AS n FROM availability WHERE resident_id=?',[(int)$r['resident_id']])['n']??0);
    $rated=(int)(row('SELECT COUNT(*) AS n FROM chore_rating cr JOIN chore c ON c.chore_id=cr.chore_id WHERE cr.resident_id=? AND c.is_active=1',[(int)$r['resident_id']])['n']??0);
    $total=(int)(row('SELECT COUNT(*) AS n FROM chore WHERE is_active=1')['n']??0);
    return ['resident_id'=>(int)$r['resident_id'],'name'=>$r['name'],'username'=>$r['username'],'joined_at'=>isoUtc($r['joined_at']),'availability_saved'=>$availability===7,'rated_count'=>$rated,'chore_count'=>$total];
}
