<?php

namespace App\Core\Exceptions;

use Exception;

class AIServiceException extends Exception
{
    protected $message = 'AI service error';
    protected $code = 503;
}