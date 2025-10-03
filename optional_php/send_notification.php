<?php
// send_notification.php - recebe POST JSON {to,subject,message}
$data = json_decode(file_get_contents('php://input'), true);
$to = $data['to'] ?? '';
$subject = $data['subject'] ?? '';
$message = $data['message'] ?? '';
$headers = 'From: no-reply@escola.local' . "\r\n" . 'Reply-To: no-reply@escola.local';

if ($to) {
  $ok = mail($to, $subject, $message, $headers);
  echo json_encode(['ok'=>$ok]);
} else {
  http_response_code(400);
  echo json_encode(['error'=>'missing to']);
}
